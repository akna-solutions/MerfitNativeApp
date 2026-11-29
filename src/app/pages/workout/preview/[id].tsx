import { Ionicons } from "@expo/vector-icons";
import { Image } from "expo-image";
import { LinearGradient } from "expo-linear-gradient";
import { useLocalSearchParams, useRouter } from "expo-router";
import { useCallback, useEffect, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { ApiError } from "../../../../services/api/client";
import { WorkoutDetail, WorkoutExerciseSummary } from "../../../../services/api/types";
import { getWorkoutDetail } from "../../../../services/api/workouts";
import { useRequireAuth } from "../../../../shared/auth/access";
import { DumbbellSpinner } from "../../../../shared/motion/DumbbellSpinner";
import { useTheme } from "../../../../shared/theme/ThemeContext";
import { OnboardingButton } from "../../onboarding/components/OnboardingButton";

function exerciseMeta(exercise: WorkoutExerciseSummary) {
  const parts: string[] = [`${exercise.sets} set`];
  if (exercise.reps) parts.push(`${exercise.reps} tekrar`);
  if (exercise.durationSeconds) parts.push(`${exercise.durationSeconds} sn`);
  if (exercise.restSeconds) parts.push(`${exercise.restSeconds} sn dinlenme`);
  return parts.join(" · ");
}

/**
 * Antrenman detayi (salt okunur onizleme): misafir dahil herkes aciklamayi, egzersizleri, gorselleri ve talimatlari
 * inceleyebilir (GET /api/workouts/{id}). "Antrenmana başla" sunucuda oturum acar, set ve gecmis kaydeder; bu yuzden
 * uyelik ister. Uye kullanicida dogrudan aktif antrenman ekranina gecilir.
 */
export default function WorkoutPreviewRoute() {
  const router = useRouter();
  const { colors } = useTheme();
  const requireAuth = useRequireAuth();
  const { id, title } = useLocalSearchParams<{ id: string; title?: string }>();
  const [workout, setWorkout] = useState<WorkoutDetail | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const [expanded, setExpanded] = useState<number | null>(null);

  const load = useCallback(async () => {
    setErrorMessage(null);
    const numericId = Number(id);
    if (!Number.isInteger(numericId) || numericId <= 0) {
      setErrorMessage("Antrenman bulunamadı.");
      return;
    }
    try {
      setWorkout(await getWorkoutDetail(numericId));
    } catch (error) {
      setErrorMessage(
        error instanceof ApiError && error.status === 404
          ? "Bu antrenman artık yayında değil."
          : error instanceof ApiError && error.isUnauthorized
            ? "Antrenman detayı şu an görüntülenemiyor. Lütfen daha sonra tekrar dene."
            : error instanceof ApiError
              ? error.message
              : "Antrenman yüklenemedi. Lütfen tekrar dene.",
      );
    }
  }, [id]);

  useEffect(() => {
    void load();
  }, [load]);

  const start = () => {
    const activeRoute = `/pages/workout/active/${id}`;
    requireAuth(
      "startWorkout",
      () =>
        router.replace({
          pathname: "/pages/workout/active/[id]",
          params: { id: String(id), title: workout?.title ?? title ?? "" },
        } as never),
      { returnTo: activeRoute },
    );
  };

  const goBack = () => (router.canGoBack() ? router.back() : router.replace("/pages/workouts" as never));

  return (
    <View style={[styles.root, { backgroundColor: colors.background }]} testID="workout-preview">
      <SafeAreaView style={styles.flex} edges={["top", "bottom"]}>
        <View style={styles.header}>
          <Pressable
            onPress={goBack}
            hitSlop={12}
            accessibilityRole="button"
            accessibilityLabel="Geri"
            style={[styles.backButton, { backgroundColor: colors.inputBackground }]}
          >
            <Ionicons name="chevron-back" size={20} color={colors.text} />
          </Pressable>
          <Text style={[styles.headerTitle, { color: colors.text }]} numberOfLines={1}>
            {workout?.title ?? title ?? "Antrenman"}
          </Text>
          <View style={styles.backButton} />
        </View>

        {!workout && !errorMessage ? (
          <View style={styles.centered}>
            <DumbbellSpinner color={colors.primary} size="large" />
          </View>
        ) : errorMessage ? (
          <View style={styles.centered}>
            <Text style={[styles.errorText, { color: colors.textSecondary }]}>{errorMessage}</Text>
            <Text style={[styles.retryLabel, { color: colors.primary }]} onPress={() => void load()}>
              Tekrar dene
            </Text>
          </View>
        ) : workout ? (
          <>
            <ScrollView style={styles.flex} contentContainerStyle={styles.scrollContent} showsVerticalScrollIndicator={false}>
              <View style={[styles.hero, { borderColor: colors.border, backgroundColor: colors.card }]}>
                {workout.imageUrl ? (
                  <Image source={{ uri: workout.imageUrl }} style={StyleSheet.absoluteFill} contentFit="cover" />
                ) : null}
                <LinearGradient
                  colors={["rgba(5,5,5,0)", "rgba(5,5,5,0.55)", "rgba(5,5,5,0.94)"]}
                  style={StyleSheet.absoluteFill}
                />
                <View style={styles.heroContent}>
                  <Text style={styles.heroTitle}>{workout.title}</Text>
                  {workout.tagline ? <Text style={styles.heroTagline}>{workout.tagline}</Text> : null}
                  <Text style={styles.heroMeta}>
                    {workout.durationMin} dk · {workout.category}
                    {workout.muscleGroup ? ` · ${workout.muscleGroup}` : ""}
                  </Text>
                </View>
              </View>

              {workout.description ? (
                <Text style={[styles.description, { color: colors.textSecondary }]}>{workout.description}</Text>
              ) : null}

              {workout.equipment.length > 0 ? (
                <View style={styles.chips}>
                  {workout.equipment.map((item) => (
                    <View key={item} style={[styles.chip, { borderColor: colors.border, backgroundColor: colors.inputBackground }]}>
                      <Text style={[styles.chipLabel, { color: colors.text }]}>{item}</Text>
                    </View>
                  ))}
                </View>
              ) : null}

              <Text style={[styles.sectionTitle, { color: colors.text }]}>
                Egzersizler ({workout.exercises.length})
              </Text>
              <View style={styles.exercises}>
                {[...workout.exercises]
                  .sort((a, b) => a.order - b.order)
                  .map((exercise, index) => {
                    const details = [exercise.description, exercise.instructions].filter(
                      (text): text is string => typeof text === "string" && text.trim().length > 0,
                    );
                    const isOpen = expanded === exercise.exerciseId;
                    return (
                      <Pressable
                        key={`${exercise.exerciseId}-${index}`}
                        testID={`preview-exercise-${exercise.exerciseId}`}
                        onPress={details.length > 0 ? () => setExpanded(isOpen ? null : exercise.exerciseId) : undefined}
                        accessibilityRole={details.length > 0 ? "button" : undefined}
                        accessibilityState={details.length > 0 ? { expanded: isOpen } : undefined}
                        style={[styles.exercise, { backgroundColor: colors.card, borderColor: colors.border }]}
                      >
                        <View style={styles.exerciseRow}>
                          {exercise.imageUrl ? (
                            <Image source={{ uri: exercise.imageUrl }} style={styles.thumb} contentFit="cover" />
                          ) : (
                            <View style={[styles.thumb, styles.thumbEmpty, { backgroundColor: colors.inputBackground }]}>
                              <Ionicons name="barbell-outline" size={20} color={colors.textSecondary} />
                            </View>
                          )}
                          <View style={styles.exerciseText}>
                            <Text style={[styles.exerciseName, { color: colors.text }]}>
                              {index + 1}. {exercise.name}
                            </Text>
                            <Text style={[styles.exerciseMeta, { color: colors.textSecondary }]}>{exerciseMeta(exercise)}</Text>
                          </View>
                          {details.length > 0 ? (
                            <Ionicons name={isOpen ? "chevron-up" : "chevron-down"} size={16} color={colors.textSecondary} />
                          ) : null}
                        </View>
                        {isOpen
                          ? details.map((text, i) => (
                              <Text key={i} style={[styles.exerciseDetail, { color: colors.textSecondary }]}>
                                {text}
                              </Text>
                            ))
                          : null}
                      </Pressable>
                    );
                  })}
              </View>
            </ScrollView>
            <View style={styles.footer}>
              <OnboardingButton label="Antrenmana başla" onPress={start} />
            </View>
          </>
        ) : null}
      </SafeAreaView>
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  flex: { flex: 1 },
  header: { flexDirection: "row", alignItems: "center", paddingHorizontal: 24, paddingTop: 4, gap: 12 },
  headerTitle: { flex: 1, fontSize: 16, fontWeight: "700", textAlign: "center" },
  backButton: { width: 36, height: 36, borderRadius: 18, alignItems: "center", justifyContent: "center" },
  centered: { flex: 1, alignItems: "center", justifyContent: "center", gap: 12, paddingHorizontal: 32 },
  errorText: { fontSize: 14, textAlign: "center" },
  retryLabel: { fontSize: 13, fontWeight: "700" },
  scrollContent: { paddingHorizontal: 24, paddingTop: 16, paddingBottom: 24 },
  hero: { height: 220, borderRadius: 22, overflow: "hidden", borderWidth: StyleSheet.hairlineWidth, justifyContent: "flex-end" },
  heroContent: { padding: 18, gap: 4 },
  heroTitle: { color: "#FFFFFF", fontSize: 22, fontWeight: "700" },
  heroTagline: { color: "rgba(255,255,255,0.8)", fontSize: 13 },
  heroMeta: { color: "rgba(255,255,255,0.72)", fontSize: 12, fontWeight: "600", marginTop: 4 },
  description: { fontSize: 14, lineHeight: 21, marginTop: 18 },
  chips: { flexDirection: "row", flexWrap: "wrap", gap: 8, marginTop: 16 },
  chip: { borderRadius: 14, borderWidth: StyleSheet.hairlineWidth, paddingHorizontal: 12, paddingVertical: 6 },
  chipLabel: { fontSize: 12, fontWeight: "600" },
  sectionTitle: { fontSize: 16, fontWeight: "700", marginTop: 24, marginBottom: 12 },
  exercises: { gap: 10 },
  exercise: { borderRadius: 16, borderWidth: StyleSheet.hairlineWidth, padding: 12, gap: 10 },
  exerciseRow: { flexDirection: "row", alignItems: "center", gap: 12 },
  thumb: { width: 56, height: 56, borderRadius: 12 },
  thumbEmpty: { alignItems: "center", justifyContent: "center" },
  exerciseText: { flex: 1 },
  exerciseName: { fontSize: 14, fontWeight: "700" },
  exerciseMeta: { fontSize: 12, marginTop: 3 },
  exerciseDetail: { fontSize: 13, lineHeight: 19 },
  footer: { paddingHorizontal: 24, paddingTop: 8, paddingBottom: 8 },
});
