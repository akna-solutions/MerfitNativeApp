import { Ionicons } from "@expo/vector-icons";
import { usePathname, useRouter, type Href } from "expo-router";
import { ReactNode } from "react";
import { StyleSheet, Text, View } from "react-native";
import { SafeAreaView } from "react-native-safe-area-context";

import { OnboardingButton } from "../../app/pages/onboarding/components/OnboardingButton";
import { DumbbellSpinner } from "../motion/DumbbellSpinner";
import { useTheme } from "../theme/ThemeContext";
import { useAuth } from "./AuthContext";
import { AUTH_REASON_MESSAGES, AuthReason, loginHref, registerHref } from "./access";

type Props = {
  reason: AuthReason;
  children: ReactNode;
  /** Sekme ekranlarinda butonlar alttaki navbar'in ustunde kalsin diye bosluk birakilir. */
  inTabs?: boolean;
  /** Giristen sonra donulecek rota; verilmezse bu ekranin kendisi. */
  returnTo?: string;
  icon?: keyof typeof Ionicons.glyphMap;
};

/**
 * Uyelik gerektiren bir ekranin kapisi (misafir modu). Uye kullanicida ekranin kendisi gosterilir. Misafir bu ekrana
 * bir sekiler/deep link ile geldiyse kendiliginden login'e atilmaz (geri tusuyla donguye girmesin); bunun yerine
 * nedenini anlatan sade bir ekran ve "Giriş yap" / "Ücretsiz hesap oluştur" secenekleri gosterilir.
 */
export function AuthGate({ reason, children, inTabs = false, returnTo, icon = "lock-closed-outline" }: Props) {
  const { status } = useAuth();
  if (status === "signedIn") return <>{children}</>;
  return <AuthRequiredPrompt reason={reason} inTabs={inTabs} returnTo={returnTo} icon={icon} loading={status === "loading"} />;
}

function AuthRequiredPrompt({
  reason,
  inTabs,
  returnTo,
  icon,
  loading,
}: {
  reason: AuthReason;
  inTabs: boolean;
  returnTo?: string;
  icon: keyof typeof Ionicons.glyphMap;
  loading: boolean;
}) {
  const router = useRouter();
  const pathname = usePathname();
  const { colors } = useTheme();
  const target = returnTo ?? pathname;

  if (loading) {
    return (
      <View style={[styles.container, styles.centered, { backgroundColor: colors.background }]}>
        <DumbbellSpinner color={colors.primary} size="large" />
      </View>
    );
  }

  return (
    <SafeAreaView style={[styles.container, { backgroundColor: colors.background }]} edges={["top", "bottom"]} testID="auth-gate">
      <View style={styles.content}>
        <View style={[styles.badge, { backgroundColor: colors.cardActive, borderColor: colors.primary }]}>
          <Ionicons name={icon} size={30} color={colors.primary} />
        </View>
        <Text style={[styles.title, { color: colors.text }]} accessibilityRole="header">
          Üyelere özel
        </Text>
        <Text style={[styles.description, { color: colors.textSecondary }]} testID="auth-gate-message">
          {AUTH_REASON_MESSAGES[reason]}
        </Text>
      </View>
      <View style={[styles.actions, inTabs && styles.actionsInTabs]}>
        <OnboardingButton label="Giriş yap" onPress={() => router.push(loginHref({ reason, returnTo: target }))} />
        <OnboardingButton
          variant="text"
          label="Ücretsiz hesap oluştur"
          onPress={() => router.push(registerHref({ reason, returnTo: target }))}
        />
        {!inTabs ? (
          <OnboardingButton
            variant="text"
            label="Keşfetmeye devam et"
            onPress={() => (router.canGoBack() ? router.back() : router.replace("/pages/dashboard" as Href))}
          />
        ) : null}
      </View>
    </SafeAreaView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1, paddingHorizontal: 24 },
  centered: { alignItems: "center", justifyContent: "center" },
  content: { flex: 1, alignItems: "center", justifyContent: "center", gap: 12 },
  badge: {
    width: 72,
    height: 72,
    borderRadius: 36,
    borderWidth: 1.5,
    alignItems: "center",
    justifyContent: "center",
    marginBottom: 8,
  },
  title: { fontSize: 24, fontWeight: "700", textAlign: "center" },
  description: { fontSize: 15, lineHeight: 22, textAlign: "center" },
  actions: { gap: 8, paddingBottom: 16 },
  // Alttaki navbar'in ustunde kalsin.
  actionsInTabs: { paddingBottom: 120 },
});
