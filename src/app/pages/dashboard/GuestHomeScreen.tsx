import { Ionicons } from "@expo/vector-icons";
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useMemo, useState } from "react";
import { Pressable, ScrollView, StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { getCampaigns } from "../../../services/api/campaigns";
import { CampaignListItem } from "../../../services/api/types";
import { getWorkouts } from "../../../services/api/workouts";
import { AuthReason, useRequireAuth } from "../../../shared/auth/access";
import { useNavigationGuard } from "../../../shared/navigation/useNavigationGuard";
import { useTheme } from "../../../shared/theme/ThemeContext";
import { workoutPreviewHref } from "../../../shared/workout/previewRoute";
import { FeaturedWorkout } from "../workouts/components/FeaturedWorkout";
import { WorkoutGrid } from "../workouts/components/WorkoutGrid";
import { mapApiWorkout } from "../workouts/WorkoutsScreen";
import { Workout } from "../workouts/types";
import { CampaignsSection } from "./components/CampaignsSection";

type LoadState<T> = { data: T; loading: boolean; error: boolean };

type PersonalEntry = {
  id: string;
  reason: AuthReason;
  title: string;
  meta: string;
  icon: keyof typeof Ionicons.glyphMap;
  route: string;
};

// Uyelere ozel bolumlerin girisleri: dokununca misafirde nedenini anlatan Login / Register ekrani acilir, giristen
// sonra dogrudan ilgili ekrana donulur. Surekli uyari veya banner degil; ana sayfadaki normal menu satirlaridir.
const PERSONAL_ENTRIES: PersonalEntry[] = [
  {
    id: "plan",
    reason: "workoutPlan",
    title: "Antrenman Programım",
    meta: "Sana özel haftalık program",
    icon: "calendar-outline",
    route: "/pages/workout/plan",
  },
  {
    id: "nutrition",
    reason: "nutrition",
    title: "Beslenme Programım",
    meta: "Kalori ve makro hedeflerin",
    icon: "restaurant-outline",
    route: "/pages/nutrition",
  },
  {
    id: "progress",
    reason: "progress",
    title: "İlerlemem",
    meta: "Gelişimini adım adım takip et",
    icon: "stats-chart-outline",
    route: "/pages/progress",
  },
];

/**
 * Misafir ana sayfasi (giris yapmamis kullanici). Uye ana sayfasindaki (DashboardScreen) kisisel kartlar yerine
 * herkese acik icerik gosterilir: one cikan antrenman, populer antrenmanlar ve yayindaki kampanyalar. Kisisel
 * bolumler ayni tasarim dilindeki menu satirlariyla acilir ve uyelik ister (bkz. shared/auth/access.ts).
 */
export function GuestHomeScreen() {
  const router = useRouter();
  const { colors } = useTheme();
  const guard = useNavigationGuard();
  const requireAuth = useRequireAuth();

  const [workouts, setWorkouts] = useState<LoadState<Workout[]>>({ data: [], loading: true, error: false });
  const [campaigns, setCampaigns] = useState<LoadState<CampaignListItem[]>>({ data: [], loading: true, error: false });

  const loadWorkouts = useCallback(async () => {
    setWorkouts((previous) => ({ ...previous, loading: true, error: false }));
    try {
      const page = await getWorkouts({ pageSize: 12 });
      setWorkouts({ data: page.items.map(mapApiWorkout), loading: false, error: false });
    } catch {
      setWorkouts((previous) => ({ ...previous, loading: false, error: true }));
    }
  }, []);

  const loadCampaigns = useCallback(async (signal?: AbortSignal) => {
    setCampaigns((previous) => ({ ...previous, loading: true, error: false }));
    try {
      const response = await getCampaigns(signal);
      setCampaigns({ data: response, loading: false, error: false });
    } catch {
      if (signal?.aborted) return;
      setCampaigns((previous) => ({ ...previous, loading: false, error: true }));
    }
  }, []);

  useFocusEffect(
    useCallback(() => {
      const controller = new AbortController();
      void loadWorkouts();
      void loadCampaigns(controller.signal);
      return () => controller.abort();
    }, [loadWorkouts, loadCampaigns]),
  );

  const featured = useMemo(() => workouts.data.find((w) => w.featured) ?? workouts.data[0], [workouts.data]);
  const popular = useMemo(() => workouts.data.filter((w) => w.id !== featured?.id).slice(0, 6), [workouts.data, featured]);

  const openWorkout = guard((workout: Workout) => router.push(workoutPreviewHref(workout.id, workout.title)));

  return (
    <View style={[styles.root, { backgroundColor: colors.background }]} testID="guest-home">
      <SafeAreaView style={styles.flex} edges={["top"]}>
        <ScrollView style={styles.flex} contentContainerStyle={styles.scrollContent} showsVerticalScrollIndicator={false}>
          <View style={[styles.padded, styles.headerRow]}>
            <View style={styles.headerText}>
              <Text style={[styles.greeting, { color: colors.text }]} accessibilityRole="header">
                MB FIT'e hoş geldin
              </Text>
              <Text style={[styles.subtitle, { color: colors.textSecondary }]}>
                Antrenmanları ve MB Shop'u keşfet.
              </Text>
            </View>
            <Pressable
              testID="guest-profile-button"
              onPress={guard(() => requireAuth("profile", () => router.navigate("/pages/profile" as never), { returnTo: "/pages/profile" }))}
              hitSlop={8}
              style={[styles.iconButton, { backgroundColor: colors.inputBackground, borderColor: colors.border }]}
              accessibilityRole="button"
              accessibilityLabel="Giriş yap veya hesap oluştur"
            >
              <Ionicons name="person-outline" size={19} color={colors.text} />
            </Pressable>
          </View>

          <View style={[styles.padded, styles.gapTop]}>
            {featured ? (
              <FeaturedWorkout workout={featured} onPress={() => openWorkout(featured)} />
            ) : workouts.error ? (
              <Pressable onPress={() => void loadWorkouts()} style={styles.errorBox} accessibilityRole="button">
                <Text style={[styles.errorText, { color: colors.textSecondary }]}>Antrenmanlar yüklenemedi.</Text>
                <Text style={[styles.retryLabel, { color: colors.primary }]}>Tekrar dene</Text>
              </Pressable>
            ) : null}
          </View>

          <View style={[styles.padded, styles.gapTop]}>
            <Text style={[styles.sectionTitle, { color: colors.text }]}>Sana özel</Text>
            <View style={styles.entries}>
              {PERSONAL_ENTRIES.map((entry) => (
                <Pressable
                  key={entry.id}
                  testID={`guest-entry-${entry.id}`}
                  onPress={guard(() =>
                    requireAuth(entry.reason, () => router.push(entry.route as never), { returnTo: entry.route }),
                  )}
                  style={[styles.entry, { backgroundColor: colors.card, borderColor: colors.border }]}
                  accessibilityRole="button"
                >
                  <Ionicons name={entry.icon} size={20} color={colors.primary} />
                  <View style={styles.entryText}>
                    <Text style={[styles.entryTitle, { color: colors.text }]}>{entry.title}</Text>
                    <Text style={[styles.entryMeta, { color: colors.textSecondary }]}>{entry.meta}</Text>
                  </View>
                  <Ionicons name="chevron-forward" size={16} color={colors.textSecondary} />
                </Pressable>
              ))}
            </View>
          </View>

          {popular.length > 0 ? (
            <View style={[styles.padded, styles.gapTop]}>
              <WorkoutGrid
                title="Popüler antrenmanlar"
                workouts={popular}
                onSelect={openWorkout}
                onSeeAll={guard(() => router.navigate("/pages/workouts" as never))}
              />
            </View>
          ) : null}

          <View style={styles.gapTop}>
            <CampaignsSection
              campaigns={campaigns.data}
              loading={campaigns.loading}
              error={campaigns.error}
              onRetry={() => void loadCampaigns()}
              onSelect={guard((campaign: CampaignListItem) =>
                router.push({ pathname: "/pages/campaigns/[id]", params: { id: String(campaign.id) } } as never),
              )}
            />
          </View>
        </ScrollView>
      </SafeAreaView>
    </View>
  );
}

const styles = StyleSheet.create({
  root: { flex: 1 },
  flex: { flex: 1 },
  scrollContent: { paddingTop: 16, paddingBottom: 156 },
  padded: { paddingHorizontal: 24 },
  gapTop: { marginTop: 28 },
  headerRow: { flexDirection: "row", alignItems: "center", gap: 12 },
  headerText: { flex: 1 },
  greeting: { fontSize: 24, fontWeight: "700" },
  subtitle: { fontSize: 14, marginTop: 4 },
  iconButton: {
    width: 40,
    height: 40,
    borderRadius: 20,
    borderWidth: StyleSheet.hairlineWidth,
    alignItems: "center",
    justifyContent: "center",
  },
  sectionTitle: { fontSize: 16, fontWeight: "700", marginBottom: 12 },
  entries: { gap: 10 },
  entry: {
    flexDirection: "row",
    alignItems: "center",
    gap: 12,
    borderRadius: 18,
    borderWidth: StyleSheet.hairlineWidth,
    padding: 16,
  },
  entryText: { flex: 1 },
  entryTitle: { fontSize: 15, fontWeight: "700" },
  entryMeta: { fontSize: 12, marginTop: 2 },
  errorBox: { alignItems: "center", gap: 8, paddingVertical: 32 },
  errorText: { fontSize: 13, textAlign: "center" },
  retryLabel: { fontSize: 13, fontWeight: "700" },
});
