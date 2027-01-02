import { useRouter } from "expo-router";
import { useEffect, useRef, useState } from "react";
import {
    Alert,
    AppState,
    KeyboardAvoidingView,
    Platform,
    ScrollView,
    StyleSheet,
    Text,
    View,
} from "react-native";
import { DumbbellSpinner } from "../../../shared/motion/DumbbellSpinner";
import { SafeAreaView } from "react-native-safe-area-context";

import { ApiError } from "../../../services/api/client";
import {
  LogWorkoutSetRequest,
  WorkoutSession as ApiWorkoutSession,
} from "../../../services/api/types";
import {
    cancelWorkoutSession,
    completeWorkoutSession,
    logWorkoutSet,
    startWorkoutSession,
} from "../../../services/api/workoutSessions";
import { OnboardingButton } from "../onboarding/components/OnboardingButton";
import { ExerciseInfo } from "./components/ExerciseInfo";
import { ExerciseVideo } from "./components/ExerciseVideo";
import { ExitWorkoutModal } from "./components/ExitWorkoutModal";
import { PauseOverlay } from "./components/PauseOverlay";
import { RestTimer } from "./components/RestTimer";
import { SetInput } from "./components/SetInput";
import { SetTracker } from "./components/SetTracker";
import { WorkoutComplete } from "./components/WorkoutComplete";
import { WorkoutProgress } from "./components/WorkoutProgress";
import { WorkoutTopBar } from "./components/WorkoutTopBar";
import { requestAchievementCheck } from "../../../shared/achievements/useAchievementCelebration";
import { DumbbellDashPanel } from "../../../shared/miniGame/dumbbellDash/DumbbellDashPanel";
import { useTheme } from "../../../shared/theme/ThemeContext";
import { adjustRestEndsAt, remainingRestSeconds, restEndsAt } from "../../../shared/workout/restClock";
import { initialWeight, nextSetNumber } from "../../../shared/workout/progression";
import { SetQualityInput } from "./components/SetQualityInput";
import { estimateWorkoutCalories, formatKg } from "../../../shared/workoutHistory/format";
import { Exercise, ExerciseProgress, WorkoutPhase, WorkoutSession } from "./types";
import { WorkoutSummary } from "./WorkoutSummary";

type Props = {
  workoutId: string;
  workoutTitle?: string;
  /** Kisisel plandan ("Bugünün Antrenmanı") baslatildiysa dolu gelir; hedef set/tekrar
   * degerlerinin genel katalog yerine kisisel WorkoutPlanExercise'dan okunmasini saglar. */
  workoutPlanDayId?: string;
};

type PersonalRecord = { exerciseName: string; weight: number; reps: number };

export type SaveStatus = "idle" | "saving" | "saved" | "error";

/** Sunucuya gonderilen (veya gonderilmeye calisilan) tek bir set kaydi. */
type SetLogEntry = {
  sessionExerciseId: number;
  request: LogWorkoutSetRequest;
  status: "pending" | "saved" | "failed";
  error?: unknown;
  promise: Promise<void>;
};

const MAX_WEIGHT_KG = 1000;

/** "Geçen sefer" satırı: aynı set numarasındaki (yoksa son) setin ağırlık/tekrarı. */
function describeLastSet(exercise: Exercise, setNumber: number): string | null {
  const last = exercise.lastSets[setNumber - 1] ?? exercise.lastSets[exercise.lastSets.length - 1];
  if (!last) return null;
  const weightLabel = last.weight && last.weight > 0 ? formatKg(last.weight) : "Vücut ağırlığı";
  return last.reps ? `${weightLabel} × ${last.reps}` : weightLabel;
}

function initialWeightFor(exercise: Exercise): string {
  return initialWeight(exercise.progression, exercise.lastSets);
}

function formatDuration(totalSeconds: number) {
  const minutes = Math.floor(totalSeconds / 60);
  const seconds = totalSeconds % 60;
  return `${minutes}:${seconds.toString().padStart(2, "0")}`;
}

/** Backend'in CustomerWorkoutSessionDto'sunu (services/api/types.ts) ekranin WorkoutSession sekline cevirir. */
function mapApiSession(api: ApiWorkoutSession): {
  session: WorkoutSession;
  previousBest: Record<string, { weight: number; reps: number }>;
} {
  const previousBest: Record<string, { weight: number; reps: number }> = {};

  const exercises: Exercise[] = api.exercises.map((ex) => {
    // sessionExerciseId'yi string id olarak kullanıyoruz; set loglarken
    // Number(exercise.id) ile geri backend'in beklediği kimliğe dönüyoruz.
    const id = String(ex.sessionExerciseId);
    const best = ex.previousBest
      ? { weight: ex.previousBest.weightKg, reps: ex.previousBest.reps }
      : null;
    if (best) {
      previousBest[id] = best;
    }
    return {
      id,
      name: ex.name,
      sets: ex.targetSets || 1,
      reps: ex.targetReps ?? 10,
      restSec: ex.restSeconds ?? 60,
      video: ex.videoUrl,
      imageUrl: ex.imageUrl ?? "",
      // Eski backend alanı göndermiyorsa güvenli taraf: ağırlık zorunlu.
      requiresWeight: ex.requiresWeight ?? true,
      lastSets: (ex.lastPerformance?.sets ?? []).map((set) => ({
        weight: set.weightKg,
        reps: set.reps,
      })),
      previousBest: best,
      repsMax: ex.targetRepsMax ?? null,
      progression: ex.progression
        ? {
            message: ex.progression.message,
            suggestedWeightKg: ex.progression.suggestedWeightKg,
            previousWeightKg: ex.progression.previousWeightKg,
            isConfident: ex.progression.isConfident,
          }
        : null,
      exerciseId: ex.exerciseId,
      targetRir: ex.targetRir ?? null,
    };
  });

  return {
    session: { id: String(api.id), title: api.title, exercises },
    previousBest,
  };
}

export function ActiveWorkout({ workoutId, workoutTitle, workoutPlanDayId }: Props) {
  const router = useRouter();
  const { colors } = useTheme();

  const [sessionId, setSessionId] = useState<number | null>(null);
  const [session, setSession] = useState<WorkoutSession | null>(null);
  const [isLoading, setIsLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [personalRecords, setPersonalRecords] = useState<PersonalRecord[]>([]);
  const [serverCalories, setServerCalories] = useState<number | null>(null);
  // Sunucu antrenmani dogrulamadiysa nedenler (puan/seri/rekor icin sayilmadi); dogrulandiysa null.
  const [unverifiedReasons, setUnverifiedReasons] = useState<string[] | null>(null);

  const [exerciseIndex, setExerciseIndex] = useState(0);
  const [phase, setPhase] = useState<WorkoutPhase>("exercise");
  const [progress, setProgress] = useState<Record<string, ExerciseProgress>>({});
  const [weightInput, setWeightInput] = useState("");
  const [repsInput, setRepsInput] = useState("");
  const [restRemaining, setRestRemaining] = useState(0);
  const [elapsedSec, setElapsedSec] = useState(0);
  const [exitModalVisible, setExitModalVisible] = useState(false);
  const [inputError, setInputError] = useState<string | null>(null);
  // Set kalitesi: RIR (opsiyonel), isinma ve basarisiz set isaretleri. Her setten sonra sifirlanir.
  const [rirInput, setRirInput] = useState<number | null>(null);
  const [isWarmupSet, setIsWarmupSet] = useState(false);
  const [isFailedSet, setIsFailedSet] = useState(false);
  const [saveStatus, setSaveStatus] = useState<SaveStatus>("idle");
  const [saveError, setSaveError] = useState<string | null>(null);
  // Dinlenirken oynanan mini oyun. Yalnizca dinlenme ekraninda acilabilir; antrenman durumuna dokunmaz.
  const [isGameOpen, setIsGameOpen] = useState(false);
  const [isGamePlaying, setIsGamePlaying] = useState(false);

  const phaseBeforePause = useRef<WorkoutPhase>("exercise");
  const pendingAdvanceExercise = useRef(false);
  const restTotalSec = useRef(0);
  /** Dinlenmenin bitecegi an (epoch ms); dinlenme disinda (veya duraklatilmisken) null. */
  const restEndsAtRef = useRef<number | null>(null);
  // Set kayıtları arka planda gönderilir; antrenman tamamlanmadan önce hepsinin
  // sunucuya ulaştığından emin olmak için burada tutulur (anahtar: "egzersiz:set").
  const setLogs = useRef(new Map<string, SetLogEntry>());
  const isSavingRef = useRef(false);

  // Antrenmani baslat: workoutId'ye karsilik gelen Workout icin backend'de
  // yeni bir WorkoutSession olusturur ve egzersiz/set sablonunu getirir.
  useEffect(() => {
    let isMounted = true;
    (async () => {
      try {
        // Kisisel antrenman motoru gunlerinde katalog antrenmani yoktur (id "day-<planDayId>" gelir).
        const parsedWorkoutId = Number(workoutId);
        const numericWorkoutId = Number.isFinite(parsedWorkoutId) && parsedWorkoutId > 0 ? parsedWorkoutId : null;
        const numericPlanDayId = workoutPlanDayId ? Number(workoutPlanDayId) : undefined;
        const apiSession = await startWorkoutSession(numericWorkoutId, numericPlanDayId);
        if (!isMounted) return;

        const { session: mapped } = mapApiSession(apiSession);
        setSessionId(apiSession.id);
        setSession(mapped);
        setProgress(
          Object.fromEntries(
            mapped.exercises.map((ex) => [ex.id, { currentSet: 1, completedSets: [] }]),
          ),
        );
      } catch (error) {
        if (!isMounted) return;
        if (error instanceof ApiError && error.isUnauthorized) {
          router.replace("/pages/login");
          return;
        }
        setLoadError(
          error instanceof ApiError
            ? error.message
            : "Antrenman başlatılamadı. Lütfen tekrar deneyin.",
        );
      } finally {
        if (isMounted) setIsLoading(false);
      }
    })();
    return () => {
      isMounted = false;
    };
  }, [workoutId, workoutPlanDayId, router]);

  const currentExercise = session?.exercises[exerciseIndex];
  const currentProgress = currentExercise ? progress[currentExercise.id] : undefined;

  useEffect(() => {
    if (!currentExercise) return;
    setRepsInput(`${currentExercise.reps}`);
    // Yeni egzersize geçince geçen seferki ağırlıkla başla; setler arasında kullanıcının
    // girdiği değer korunur (aynı ağırlıkla devam etmek en yaygın durum).
    setWeightInput(initialWeightFor(currentExercise));
    setInputError(null);
    setRirInput(null);
    setIsWarmupSet(false);
    setIsFailedSet(false);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [currentExercise?.id]);

  useEffect(() => {
    if (phase === "paused" || phase === "complete" || phase === "summary" || !session)
      return;
    const interval = setInterval(() => setElapsedSec((prev) => prev + 1), 1000);
    return () => clearInterval(interval);
  }, [phase, session]);

  // Dinlenme sayaci bitis anina gore hesaplanir (bkz. shared/workout/restClock): mini oyun JS thread'ini
  // mesgul etse de yavaslamaz, uygulama arka plandan donunce gecen sure dogru yansir. Oyunun kendi
  // dongusuyle hicbir baglantisi yoktur; oyun acilip kapatilmasi bu effect'i yeniden calistirmaz.
  useEffect(() => {
    if (phase !== "rest") return;
    if (restEndsAtRef.current === null) {
      // Duraklatmadan donus: kalan sure kaldigi yerden devam eder.
      restEndsAtRef.current = restEndsAt(restRemaining, Date.now());
    }
    const sync = () => {
      if (restEndsAtRef.current !== null) {
        setRestRemaining(remainingRestSeconds(restEndsAtRef.current, Date.now()));
      }
    };
    const interval = setInterval(sync, 250);
    const subscription = AppState.addEventListener("change", (next) => {
      if (next === "active") sync();
    });
    return () => {
      clearInterval(interval);
      subscription.remove();
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [phase]);

  useEffect(() => {
    // Oyun aciksa sifirda otomatik gecis yapilmaz: kullaniciya "Sonraki Sete Geç" gosterilir ve calisan oyun
    // duraklatilir (bkz. restTimeUp). Oyun kapatilinca (veya hic acilmadiysa) mevcut otomatik gecis aynen calisir.
    if (phase === "rest" && restRemaining === 0 && !isGameOpen) handleRestEnd();
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [phase, restRemaining, isGameOpen]);

  // Dinlenmeden cikilinca (sonraki set, antrenman bitti/cikis) oyun ayni render'da tamamen kapanir
  // (effect yerine render sirasinda guncelleme: kapanmis oyun bir kare bile cizilmez).
  const [gamePhase, setGamePhase] = useState(phase);
  if (gamePhase !== phase) {
    setGamePhase(phase);
    if (phase !== "rest" && phase !== "paused") {
      setIsGameOpen(false);
      setIsGamePlaying(false);
    }
  }

  if (isLoading) {
    return (
      <View style={[styles.root, styles.centered, { backgroundColor: colors.background }]}>
        <DumbbellSpinner color={colors.primary} size="large" />
      </View>
    );
  }

  if (loadError || !session || !currentExercise || !currentProgress || !sessionId) {
    return (
      <View style={[styles.root, styles.centered, { backgroundColor: colors.background }]}>
        <Text style={[styles.errorText, { color: colors.textSecondary }]}>
          {loadError ?? "Antrenman verisi yüklenemedi."}
        </Text>
        <Text style={[styles.retryLabel, { color: colors.primary }]} onPress={() => router.back()}>
          Geri dön
        </Text>
      </View>
    );
  }

  const totalSets = session.exercises.reduce((sum, ex) => sum + ex.sets, 0);
  // Dinlenmedeyken duraklatilinca dinlenme ekrani (ve acik oyun) duraklatma katmaninin altinda korunur.
  const isRestView = phase === "rest" || (phase === "paused" && phaseBeforePause.current === "rest");
  // Dinlenme suresi oyun acikken doldu: degisim, calisan oyunu bir kez duraklatir.
  const restTimeUp = phase === "rest" && restRemaining === 0;
  const totalCompletedSets = Object.values(progress).reduce(
    (sum, item) => sum + item.completedSets.length,
    0,
  );

  function sendSetLog(entry: SetLogEntry, id: number) {
    entry.status = "pending";
    entry.promise = logWorkoutSet(id, entry.sessionExerciseId, entry.request)
      .then(() => {
        entry.status = "saved";
        entry.error = undefined;
      })
      .catch((error) => {
        entry.status = "failed";
        entry.error = error;
        if (error instanceof ApiError && error.isUnauthorized) {
          router.replace("/pages/login");
        }
      });
  }

  /** Bekleyen set kayıtlarını bekler, başarısız olanları bir kez daha dener. */
  async function flushSetLogs(id: number) {
    const entries = [...setLogs.current.values()];
    await Promise.all(entries.map((entry) => entry.promise));

    const failed = entries.filter((entry) => entry.status === "failed");
    failed.forEach((entry) => sendSetLog(entry, id));
    await Promise.all(failed.map((entry) => entry.promise));

    const stillFailed = entries.find((entry) => entry.status === "failed");
    if (stillFailed) {
      throw stillFailed.error ?? new Error("Set kaydedilemedi.");
    }
  }

  /**
   * Antrenmanı sunucuda tamamlar: önce tüm setlerin kaydedilmesini bekler (aksi halde son set
   * "tamamla" isteğiyle yarışır ve kaybolur), sonra oturumu tamamlar. Hata olursa kullanıcı
   * "Tekrar dene" ile aynı işlemi yeniden başlatabilir.
   */
  async function finishOnServer() {
    if (!sessionId || isSavingRef.current || saveStatus === "saved") return;
    isSavingRef.current = true;
    setSaveStatus("saving");
    setSaveError(null);
    try {
      await flushSetLogs(sessionId);
      const summary = await completeWorkoutSession(sessionId, {
        durationSeconds: Math.max(1, elapsedSec),
        // Eski sunucular icin yedek tahmin; guncel sunucu kaloriyi sure/tur/zorluk/kiloya gore kendisi hesaplar.
        caloriesBurned: estimateWorkoutCalories(setLogs.current.size),
      });
      setServerCalories(summary.caloriesBurned ?? null);
      setUnverifiedReasons(
        summary.isVerified === false
          ? (summary.verificationIssues ?? []).map((issue) => issue.message).filter(Boolean)
          : null,
      );
      setPersonalRecords(
        summary.newPersonalRecords.map((pr) => ({
          exerciseName: pr.exerciseName,
          weight: pr.weightKg,
          reps: pr.reps,
        })),
      );
      setSaveStatus("saved");
      // Yeni rozet kazanilmis olabilir: ana sayfaya donuldugunde kutlama kontrolu beklemeden yapilsin.
      requestAchievementCheck();
    } catch (error) {
      if (error instanceof ApiError && error.isUnauthorized) {
        router.replace("/pages/login");
        return;
      }
      setSaveStatus("error");
      setSaveError(
        error instanceof ApiError
          ? error.message
          : "Antrenman sunucuya kaydedilemedi. İnternet bağlantını kontrol edip tekrar dene.",
      );
    } finally {
      isSavingRef.current = false;
    }
  }

  function leaveWorkout() {
    if (router.canGoBack()) {
      router.back();
    } else {
      router.replace("/pages/dashboard");
    }
  }

  function handleDone() {
    if (saveStatus === "error") {
      Alert.alert(
        "Antrenman kaydedilmedi",
        "Çıkarsan bu antrenman geçmişinde görünmeyecek.",
        [
          { text: "Tekrar dene", onPress: () => finishOnServer() },
          { text: "Yine de çık", style: "destructive", onPress: leaveWorkout },
        ],
      );
      return;
    }
    leaveWorkout();
  }

  function handleCompleteSet() {
    if (!currentExercise || !currentProgress || !sessionId) return;

    const reps = parseInt(repsInput, 10);
    if (!Number.isFinite(reps) || reps < 1) {
      setInputError("Tekrar sayısı en az 1 olmalı.");
      return;
    }

    const parsedWeight = parseFloat(weightInput);
    const weight = Number.isFinite(parsedWeight) ? parsedWeight : 0;
    if (currentExercise.requiresWeight && weight <= 0) {
      setInputError("Bu sette kaç kg kullandığını gir. Ağırlık 0 olamaz.");
      return;
    }
    if (weight > MAX_WEIGHT_KG) {
      setInputError(`Ağırlık en fazla ${MAX_WEIGHT_KG} kg olabilir.`);
      return;
    }
    setInputError(null);

    // Isinma setleri de numara alir ama calisma seti sayacina, hacme ve progresyona sayilmaz.
    const warmupCount = currentProgress.warmupSets ?? 0;
    const setNumber = nextSetNumber(currentProgress.completedSets.length, warmupCount);
    const isWarmup = isWarmupSet;
    const isCompleted = !isFailedSet;
    const rir = isWarmup ? null : rirInput;

    // Seti sunucuya kaydet (arka planda) - kullanıcı akışını bloklamıyoruz. Başarısız
    // kayıtlar antrenman tamamlanırken tekrar denenir (bkz. flushSetLogs).
    const entry: SetLogEntry = {
      sessionExerciseId: Number(currentExercise.id),
      request: { setNumber, weightKg: weight > 0 ? weight : null, reps, rir, isWarmup, isCompleted },
      status: "pending",
      promise: Promise.resolve(),
    };
    setLogs.current.set(`${currentExercise.id}:${setNumber}`, entry);
    sendSetLog(entry, sessionId);
    setRirInput(null);
    setIsWarmupSet(false);
    setIsFailedSet(false);

    if (isWarmup) {
      setProgress((prev) => ({
        ...prev,
        [currentExercise.id]: { ...prev[currentExercise.id], warmupSets: warmupCount + 1 },
      }));
      return;
    }

    setProgress((prev) => {
      const progressEntry = prev[currentExercise.id];
      return {
        ...prev,
        [currentExercise.id]: {
          ...progressEntry,
          completedSets: [...progressEntry.completedSets, { weight, reps, rir, isCompleted }],
        },
      };
    });

    const isLastSetOfExercise =
      currentProgress.completedSets.length + 1 >= currentExercise.sets;
    const isLastExercise = exerciseIndex >= session.exercises.length - 1;

    if (isLastSetOfExercise && isLastExercise) {
      setPhase("complete");
      finishOnServer();
      return;
    }

    pendingAdvanceExercise.current = isLastSetOfExercise;
    restTotalSec.current = currentExercise.restSec;
    restEndsAtRef.current = restEndsAt(currentExercise.restSec, Date.now());
    setRestRemaining(currentExercise.restSec);
    setPhase("rest");
  }

  function handleRestEnd() {
    if (!currentExercise) return;
    restEndsAtRef.current = null;
    if (pendingAdvanceExercise.current) {
      pendingAdvanceExercise.current = false;
      setExerciseIndex((prev) => prev + 1);
    } else {
      setProgress((prev) => ({
        ...prev,
        [currentExercise.id]: {
          ...prev[currentExercise.id],
          currentSet: prev[currentExercise.id].currentSet + 1,
        },
      }));
    }
    setPhase("exercise");
  }

  function handleAdjustRest(deltaSec: number) {
    if (restEndsAtRef.current !== null) {
      const now = Date.now();
      restEndsAtRef.current = adjustRestEndsAt(restEndsAtRef.current, deltaSec, now);
      setRestRemaining(remainingRestSeconds(restEndsAtRef.current, now));
      return;
    }
    setRestRemaining((prev) => Math.max(0, prev + deltaSec));
  }

  function handlePause() {
    if (phase === "rest" && restEndsAtRef.current !== null) {
      // Duraklatilinca dinlenme sayaci da durur (mevcut davranis); kalan sure saklanir.
      setRestRemaining(remainingRestSeconds(restEndsAtRef.current, Date.now()));
      restEndsAtRef.current = null;
    }
    phaseBeforePause.current = phase;
    setPhase("paused");
  }

  function handleResume() {
    setPhase(phaseBeforePause.current);
  }

  function handleRequestExit() {
    phaseBeforePause.current =
      phase === "paused" ? phaseBeforePause.current : phase;
    setExitModalVisible(true);
  }

  function handleSaveAndExit() {
    setExitModalVisible(false);
    if (totalCompletedSets > 0) {
      // Yapılan setler kaybolmasın: erken çıkışta da oturum, o ana kadarki setlerle
      // tamamlanır ve geçmişte görünür.
      setPhase("complete");
      finishOnServer();
      return;
    }
    if (sessionId) {
      // Hiç set yapılmadıysa kaydedilecek bir şey yok; oturum "yarım bırakıldı" olarak işaretlenir.
      cancelWorkoutSession(sessionId).catch(() => {
        // Sessizce yut - kullanici zaten ekrandan cikiyor.
      });
    }
    leaveWorkout();
  }

  if (phase === "summary") {
    return (
      <WorkoutSummary
        title={session.title}
        durationLabel={formatDuration(elapsedSec)}
        exercises={session.exercises}
        progress={progress}
        personalRecords={personalRecords}
        saveStatus={saveStatus}
        serverCalories={serverCalories}
        unverifiedReasons={unverifiedReasons}
        sessionId={sessionId}
        onDone={handleDone}
        onViewHistory={
          saveStatus === "saved" ? () => router.replace("/pages/workout/history") : undefined
        }
      />
    );
  }

  if (phase === "complete") {
    return (
      <WorkoutComplete
        durationLabel={formatDuration(elapsedSec)}
        exerciseCount={session.exercises.length}
        setCount={totalCompletedSets}
        saveStatus={saveStatus}
        saveError={saveError}
        onRetrySave={finishOnServer}
        onViewSummary={() => setPhase("summary")}
        onDone={handleDone}
      />
    );
  }

  return (
    <View style={[styles.root, { backgroundColor: colors.background }]}>
      <SafeAreaView style={styles.flex} edges={["top", "bottom"]}>
        <KeyboardAvoidingView
          style={styles.flex}
          behavior={Platform.OS === "ios" ? "padding" : undefined}
        >
          <View style={styles.header}>
            <WorkoutTopBar
              title={session.title}
              exerciseIndex={exerciseIndex}
              totalExercises={session.exercises.length}
              onClose={handleRequestExit}
              onPause={handlePause}
            />
            <View style={styles.progressGap}>
              <WorkoutProgress
                current={exerciseIndex}
                total={session.exercises.length}
              />
            </View>
          </View>

          <ScrollView
            style={styles.flex}
            contentContainerStyle={styles.scrollContent}
            keyboardShouldPersistTaps="handled"
            showsVerticalScrollIndicator={false}
            scrollEnabled={!isGamePlaying}
          >
            {isRestView ? (
              <>
                <RestTimer
                  remainingSec={restRemaining}
                  totalSec={restTotalSec.current}
                  nextExercise={
                    pendingAdvanceExercise.current
                      ? (session.exercises[exerciseIndex + 1] ?? null)
                      : null
                  }
                  onAdjust={handleAdjustRest}
                  onSkip={handleRestEnd}
                  gameOpen={isGameOpen}
                  onOpenGame={() => setIsGameOpen(true)}
                />
                {isGameOpen ? (
                  <DumbbellDashPanel
                    subtitle="Dinlenme sayacın çalışmaya devam ediyor"
                    onClose={() => {
                      setIsGameOpen(false);
                      setIsGamePlaying(false);
                    }}
                    suspended={phase === "paused" || exitModalVisible}
                    pauseSignal={restTimeUp ? 1 : 0}
                    pausedHint={restRemaining === 0 ? "Dinlenme bitti" : undefined}
                    onRunningChange={setIsGamePlaying}
                    // Dinlenme bittiyse devam eden tur bitirilebilir ama yeni tur baslatilamaz: kullanici sete doner.
                    replayBlocked={
                      restTimeUp
                        ? { message: "Dinlenme bitti, sete devam", actionLabel: "Sonraki Sete Geç", onAction: handleRestEnd }
                        : null
                    }
                  />
                ) : null}
              </>
            ) : (
              <>
                <ExerciseVideo
                  video={currentExercise.video}
                  imageUrl={currentExercise.imageUrl}
                  exerciseName={currentExercise.name}
                  paused={phase === "paused" || exitModalVisible}
                />
                <ExerciseInfo
                  name={currentExercise.name}
                  sets={currentExercise.sets}
                  reps={currentExercise.reps}
                  repsMax={currentExercise.repsMax}
                  restSec={currentExercise.restSec}
                  nextTarget={currentExercise.progression?.message}
                />
                <SetTracker
                  totalSets={currentExercise.sets}
                  currentSet={currentProgress.currentSet}
                  completedCount={currentProgress.completedSets.length}
                />
                <SetInput
                  setNumber={currentProgress.currentSet}
                  totalSets={currentExercise.sets}
                  weight={weightInput}
                  onWeightChange={(value) => {
                    setWeightInput(value);
                    setInputError(null);
                  }}
                  reps={repsInput}
                  onRepsChange={(value) => {
                    setRepsInput(value);
                    setInputError(null);
                  }}
                  weightOptional={!currentExercise.requiresWeight}
                  lastSetLabel={describeLastSet(currentExercise, currentProgress.currentSet)}
                  bestLabel={
                    currentExercise.previousBest
                      ? `${formatKg(currentExercise.previousBest.weight)} × ${currentExercise.previousBest.reps}`
                      : null
                  }
                  error={inputError}
                />
                <SetQualityInput
                  rir={rirInput}
                  onRirChange={setRirInput}
                  targetRir={currentExercise.targetRir ?? null}
                  isWarmup={isWarmupSet}
                  onWarmupChange={(value) => {
                    setIsWarmupSet(value);
                    if (value) {
                      setIsFailedSet(false);
                      setRirInput(null);
                    }
                  }}
                  isFailed={isFailedSet}
                  onFailedChange={(value) => {
                    setIsFailedSet(value);
                    if (value) setIsWarmupSet(false);
                  }}
                  warmupCount={currentProgress.warmupSets ?? 0}
                />
              </>
            )}
          </ScrollView>

          {phase === "exercise" ? (
            <View style={styles.footer}>
              <OnboardingButton
                label={isWarmupSet ? "Isınma Setini Kaydet" : "Seti Tamamla"}
                onPress={handleCompleteSet}
              />
            </View>
          ) : null}
        </KeyboardAvoidingView>
      </SafeAreaView>

      {phase === "paused" ? (
        <PauseOverlay onResume={handleResume} onExit={handleRequestExit} />
      ) : null}

      <ExitWorkoutModal
        visible={exitModalVisible}
        onContinue={() => setExitModalVisible(false)}
        onSaveAndExit={handleSaveAndExit}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  flex: { flex: 1 },
  centered: { alignItems: "center", justifyContent: "center", gap: 16, paddingHorizontal: 32 },
  errorText: { fontSize: 14, textAlign: "center" },
  retryLabel: { fontSize: 13, fontWeight: "700" },
  header: { paddingHorizontal: 20, paddingTop: 6 },
  progressGap: { marginTop: 16 },
  scrollContent: { paddingHorizontal: 24, paddingTop: 8, paddingBottom: 24 },
  footer: { paddingHorizontal: 24, paddingBottom: 10, paddingTop: 8 },
});
