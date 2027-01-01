import { ScrollView, StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { OnboardingButton } from "../onboarding/components/OnboardingButton";
import { useTheme } from "../../../shared/theme/ThemeContext";
import type { SaveStatus } from "./ActiveWorkout";
import { estimateWorkoutCalories } from "../../../shared/workoutHistory/format";
import { Exercise, ExerciseProgress } from "./types";
import { WorkoutFeedbackCard } from "./components/WorkoutFeedbackCard";

type Props = {
  title: string;
  durationLabel: string;
  exercises: Exercise[];
  progress: Record<string, ExerciseProgress>;
  personalRecords: { exerciseName: string; weight: number; reps: number }[];
  saveStatus: SaveStatus;
  onDone: () => void;
  /** Kayıt tamamlandıysa antrenman geçmişine götürür. */
  onViewHistory?: () => void;
  /**
   * Sunucunun kaydettigi antrenman kalorisi (sure, tur, zorluk ve kiloya gore tek formul; takvim, ana sayfa ve
   * kalori dengesi ayni degeri gosterir). Kayit bitene kadar null: o arada yerel tahmin gosterilir.
   */
  serverCalories?: number | null;
  /** Sunucu oturum kimligi; kayit tamamlaninca kisa degerlendirme gosterilir. */
  sessionId?: number | null;
  /**
   * Sunucu antrenmani dogrulamadiysa (cok kisa, cok az set, setler saniyeler icinde girildi...) nedenler.
   * null: dogrulandi ya da kayit henuz bitmedi.
   */
  unverifiedReasons?: string[] | null;
};

export function WorkoutSummary({
  title,
  durationLabel,
  exercises,
  progress,
  personalRecords,
  saveStatus,
  onDone,
  onViewHistory,
  serverCalories = null,
  sessionId = null,
  unverifiedReasons = null,
}: Props) {
  const { colors } = useTheme();
  const setCount = Object.values(progress).reduce(
    (sum, item) => sum + item.completedSets.length,
    0,
  );
  const volume = Object.values(progress).reduce(
    (sum, item) =>
      sum + item.completedSets.reduce((s, set) => (set.isCompleted === false ? s : s + set.weight * set.reps), 0),
    0,
  );
  const estimatedCalories = serverCalories !== null ? Math.round(serverCalories) : estimateWorkoutCalories(setCount);

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]} edges={["top", "bottom"]}>
      <View style={styles.header}>
        <Text style={[styles.title, { color: colors.textSecondary }]}>Antrenman Özeti</Text>
        <Text style={[styles.workoutTitle, { color: colors.text }]}>{title}</Text>
        <Text style={[styles.duration, { color: colors.primary }]}>{durationLabel}</Text>
      </View>

      <ScrollView style={styles.scroll} contentContainerStyle={styles.scrollContent} showsVerticalScrollIndicator={false}>
      <View style={styles.grid}>
        <StatCard label="Egzersizler" value={`${exercises.length}`} />
        <StatCard label="Setler" value={`${setCount}`} />
        <StatCard label="Kalori" value={`${estimatedCalories} kcal`} />
        <StatCard label="Hacim" value={`${volume.toLocaleString()} kg`} />
      </View>

      {unverifiedReasons ? (
        <View
          testID="workout-unverified-notice"
          accessibilityRole="summary"
          style={[styles.noticeCard, { backgroundColor: colors.dangerBackground, borderColor: colors.dangerBorder }]}
        >
          <Text style={[styles.noticeTitle, { color: colors.text }]}>Bu antrenman puana sayılmadı</Text>
          <Text style={[styles.noticeBody, { color: colors.textSecondary }]}>
            Antrenmanın geçmişine kaydedildi ama seri, MB FIT puanı, rozet ve rekorlara eklenmedi.
          </Text>
          {unverifiedReasons.map((reason) => (
            <Text key={reason} style={[styles.noticeReason, { color: colors.textSecondary }]}>
              • {reason}
            </Text>
          ))}
        </View>
      ) : null}

      {personalRecords.length > 0 ? (
        <View style={styles.prSection}>
          {personalRecords.map((pr) => (
            <View key={pr.exerciseName} style={[styles.prCard, { backgroundColor: colors.card }]}>
              <View style={[styles.prBadge, { backgroundColor: colors.primaryPressed }]}>
                <Text style={styles.prBadgeLabel}>YENİ REKOR</Text>
              </View>
              <Text style={[styles.prExercise, { color: colors.text }]}>{pr.exerciseName}</Text>
              <Text style={[styles.prValue, { color: colors.textSecondary }]}>
                {pr.weight} kg × {pr.reps} tekrar
              </Text>
            </View>
          ))}
        </View>
      ) : null}

      {saveStatus === "saved" && sessionId ? <WorkoutFeedbackCard sessionId={sessionId} exercises={exercises} /> : null}
      </ScrollView>

      <View style={styles.footer}>
        <OnboardingButton label="Bitti" onPress={onDone} isLoading={saveStatus === "saving"} />
        {onViewHistory ? (
          <View style={styles.historyGap}>
            <OnboardingButton label="Antrenman Geçmişi" onPress={onViewHistory} variant="text" />
          </View>
        ) : null}
      </View>
    </SafeAreaView>
  );
}

function StatCard({ label, value }: { label: string; value: string }) {
  const { colors } = useTheme();
  return (
    <View style={[styles.statCard, { backgroundColor: colors.card, borderColor: colors.border }]}>
      <Text style={[styles.statValue, { color: colors.text }]}>{value}</Text>
      <Text style={[styles.statLabel, { color: colors.textSecondary }]}>{label}</Text>
    </View>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    paddingHorizontal: 24,
  },
  header: { alignItems: "center", marginTop: 24 },
  title: {
    fontSize: 12,
    fontWeight: "700",
    letterSpacing: 1,
  },
  workoutTitle: {
    fontSize: 22,
    fontWeight: "700",
    marginTop: 10,
  },
  duration: {
    fontSize: 14,
    fontWeight: "600",
    marginTop: 6,
  },
  grid: { flexDirection: "row", flexWrap: "wrap", gap: 12, marginTop: 32 },
  statCard: {
    width: "47%",
    borderRadius: 16,
    padding: 18,
    borderWidth: StyleSheet.hairlineWidth,
  },
  statValue: { fontSize: 18, fontWeight: "700" },
  statLabel: { fontSize: 11, marginTop: 4 },
  prSection: { marginTop: 20, gap: 10 },
  noticeCard: { marginTop: 20, borderRadius: 16, padding: 16, borderWidth: 1, gap: 6 },
  noticeTitle: { fontSize: 15, fontWeight: "700" },
  noticeBody: { fontSize: 13, lineHeight: 18 },
  noticeReason: { fontSize: 13, lineHeight: 18 },
  prCard: {
    borderRadius: 16,
    padding: 16,
    borderWidth: 1,
    borderColor: "rgba(0,168,255,0.32)",
  },
  prBadge: {
    alignSelf: "flex-start",
    paddingHorizontal: 10,
    height: 22,
    borderRadius: 11,
    alignItems: "center",
    justifyContent: "center",
  },
  prBadgeLabel: {
    color: "#FFFFFF",
    fontSize: 10,
    fontWeight: "700",
    letterSpacing: 0.5,
  },
  prExercise: {
    fontSize: 14,
    fontWeight: "700",
    marginTop: 10,
  },
  prValue: { fontSize: 12, marginTop: 3 },
  scroll: { flex: 1 },
  scrollContent: { paddingBottom: 16 },
  footer: { paddingTop: 8, paddingBottom: 16 },
  historyGap: { marginTop: 8 },
});
