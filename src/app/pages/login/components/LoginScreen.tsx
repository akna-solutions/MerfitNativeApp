import { useLocalSearchParams, useRouter } from "expo-router";
import { useState } from "react";
import {
    KeyboardAvoidingView,
    Platform,
    Pressable,
    ScrollView,
    StyleSheet,
    Text,
    View,
} from "react-native";
import { DumbbellSpinner } from "../../../../shared/motion/DumbbellSpinner";
import { SafeAreaView } from "react-native-safe-area-context";

import { authReasonMessage, isAuthReason, registerHref, sanitizeReturnTo } from "../../../../shared/auth/access";
import { useAuth } from "../../../../shared/auth/AuthContext";
import { AppleButton } from "../../../../shared/auth/components/AppleButton";
import { GoogleButton } from "../../../../shared/auth/components/GoogleButton";
import { useAppleSignIn } from "../../../../shared/auth/useAppleSignIn";
import { useGoogleSignIn } from "../../../../shared/auth/useGoogleSignIn";
import { goToDashboardAfterAuth, goToEmailVerificationAfterAuth } from "../../../../shared/auth/navigation";
import { ApiError, isApiError, NetworkError } from "../../../../services/api/client";
import { useTheme } from "../../../../shared/theme/ThemeContext";
import { OnboardingButton } from "../../onboarding/components/OnboardingButton";
import { OnboardingInput } from "../../onboarding/components/OnboardingInput";

export function LoginScreen() {
  const router = useRouter();
  const { login } = useAuth();
  const { colors } = useTheme();
  const [emailOrUsername, setEmailOrUsername] = useState("");
  const [password, setPassword] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  // Misafir uyelik isteyen bir ozellikten geldiyse: neden giris yapmasi gerektigi gosterilir ve giristen sonra o
  // ozellige donulur (bkz. shared/auth/access.ts).
  const params = useLocalSearchParams<{ reason?: string; returnTo?: string }>();
  const reason = isAuthReason(params.reason) ? params.reason : undefined;
  const reasonMessage = authReasonMessage(reason);
  const returnTo = sanitizeReturnTo(params.returnTo);
  const google = useGoogleSignIn({ returnTo });
  const apple = useAppleSignIn({ returnTo });

  // Backend hem e-posta hem kullanici adi ile girisi destekler (bkz.
  // AuthService.FindUserByEmailOrUsernameAsync); bu yuzden burada e-posta formati zorunlu
  // tutulmaz, yalnizca alanin dolu olmasi yeterlidir.
  const identifierValid = emailOrUsername.trim().length > 0;
  const passwordValid = password.length >= 6;
  const canSubmit = identifierValid && passwordValid && !isSubmitting && !google.isLoading && !apple.isLoading;

  const handleLogin = async () => {
    if (!canSubmit) return;

    setErrorMessage(null);
    google.setErrorMessage(null);
    apple.setErrorMessage(null);
    setIsSubmitting(true);
    try {
      const result = await login({ emailOrUsername: emailOrUsername.trim(), password });
      // Dogrulanmamis hesaplar giris yapar ama once kod ekranina gider; dogrulamadan uygulamaya gecilmez.
      // Yalnizca alisveris icin kayit olmus hesap MB Shop'tan baslar.
      const shoppingOnly = result.fitnessProfileCompleted === false;
      if (result.emailConfirmed === false) {
        goToEmailVerificationAfterAuth(router, { shoppingOnly, returnTo });
      } else {
        goToDashboardAfterAuth(router, { shoppingOnly, returnTo });
      }
    } catch (error) {
      console.error("Login hatası:", error);
      if (isApiError(error)) {
        setErrorMessage(error.message);
      } else if (error instanceof NetworkError) {
        setErrorMessage("Sunucuya ulaşılamadı. İnternet bağlantınızı veya backend adresini kontrol edin.");
      } else if (error instanceof Error) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage("Giriş yapılamadı. Lütfen tekrar deneyin.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const handleForgotPassword = () => {
    const identifier = emailOrUsername.trim();
    router.push(
      identifier.includes("@")
        ? { pathname: "/pages/auth/forgot-password", params: { email: identifier } }
        : "/pages/auth/forgot-password",
    );
  };

  const handleGoogleLogin = async () => {
    setErrorMessage(null);
    const outcome = await google.start();
    if (outcome.type === "registrationRequired") {
      // Bu Google hesabiyla kayitli bir hesap yok: onboarding Google bilgileriyle on doldurulmus acilir;
      // son adimda e-posta/sifre yerine yalnizca kullanici adi sorulur.
      router.push({
        pathname: "/pages/onboarding",
        params: { google: "1", ...(reason ? { reason } : {}), ...(returnTo ? { returnTo } : {}) },
      });
    }
  };

  const handleAppleLogin = async () => {
    setErrorMessage(null);
    google.setErrorMessage(null);
    const outcome = await apple.start();
    if (outcome.type === "registrationRequired") {
      // Google ile ayni: onboarding saglayici bilgileriyle on doldurulmus acilir (kimlik bellekte, provider: apple).
      router.push({
        pathname: "/pages/onboarding",
        params: { google: "1", ...(reason ? { reason } : {}), ...(returnTo ? { returnTo } : {}) },
      });
    }
  };

  const socialError = google.errorMessage ?? apple.errorMessage;

  return (
    <KeyboardAvoidingView
      style={[styles.container, { backgroundColor: colors.background }]}
      behavior={Platform.OS === "ios" ? "padding" : undefined}
    >
      <SafeAreaView style={styles.flex} edges={["top", "bottom"]}>

        <View style={styles.header}>
          <Pressable
            onPress={() => (router.canGoBack() ? router.back() : router.replace("/pages/dashboard"))}
            hitSlop={12}
            accessibilityRole="button"
            accessibilityLabel="Geri"
            style={[styles.backButton, { backgroundColor: colors.inputBackground }]}
          >
            <Text style={[styles.backLabel, { color: colors.text }]}>←</Text>
          </Pressable>
        </View>

        <ScrollView
          style={styles.flex}
          contentContainerStyle={styles.scrollContent}
          keyboardShouldPersistTaps="handled"
          showsVerticalScrollIndicator={false}
        >
          <Text style={[styles.title, { color: colors.text }]}>Tekrar hoş geldin.</Text>
          <Text style={[styles.subtitle, { color: colors.textSecondary }]}>
            MB FIT yolculuğuna devam etmek için giriş yap.
          </Text>
          {reasonMessage ? (
            <View
              style={[styles.reasonBox, { backgroundColor: colors.cardActive, borderColor: colors.primary }]}
              testID="login-reason"
              accessibilityLiveRegion="polite"
            >
              <Text style={[styles.reasonText, { color: colors.text }]}>{reasonMessage}</Text>
            </View>
          ) : null}

          <View style={styles.form}>
            <OnboardingInput
              value={emailOrUsername}
              onChangeText={setEmailOrUsername}
              placeholder="E-posta veya kullanıcı adı"
              autoCapitalize="none"
              autoCorrect={false}
              style={styles.fieldFont}
            />
            <View style={styles.gap} />
            <OnboardingInput
              value={password}
              onChangeText={setPassword}
              placeholder="Şifre"
              secureTextEntry
              autoCapitalize="none"
              style={styles.fieldFont}
            />

            <Pressable
              onPress={handleForgotPassword}
              hitSlop={8}
              style={styles.forgotRow}
              accessibilityRole="link"
            >
              <Text style={[styles.forgotLabel, { color: colors.primary }]}>Şifreni mi unuttun?</Text>
            </Pressable>

            {errorMessage || socialError ? (
              <Text style={styles.errorText}>{errorMessage ?? socialError}</Text>
            ) : null}

            <View style={styles.dividerRow}>
              <View style={[styles.dividerLine, { backgroundColor: colors.border }]} />
              <Text style={[styles.dividerLabel, { color: colors.textSecondary }]}>veya</Text>
              <View style={[styles.dividerLine, { backgroundColor: colors.border }]} />
            </View>

            <AppleButton onPress={handleAppleLogin} loading={apple.isLoading} disabled={isSubmitting || google.isLoading} />
            <GoogleButton onPress={handleGoogleLogin} loading={google.isLoading} disabled={isSubmitting || apple.isLoading} />
          </View>
        </ScrollView>

        <View style={styles.footer}>
          {isSubmitting ? (
            <View style={[styles.loadingButton, { backgroundColor: colors.primaryPressed }]}>
              <DumbbellSpinner color="#FFFFFF" />
            </View>
          ) : (
            <OnboardingButton
              label="Giriş yap"
              onPress={handleLogin}
              disabled={!canSubmit}
            />
          )}
          <Pressable
            // Login ile kayit arasinda gecis ekran yigmaz; neden ve donus adresi korunur.
            onPress={() => router.replace(registerHref({ reason, returnTo }))}
            hitSlop={8}
            style={styles.signupRow}
          >
            <Text style={[styles.signupText, { color: colors.textSecondary }]}>
              Hesabın yok mu?{" "}
              <Text style={[styles.signupLink, { color: colors.primary }]}>Kayıt ol</Text>
            </Text>
          </Pressable>
        </View>
      </SafeAreaView>
    </KeyboardAvoidingView>
  );
}

const styles = StyleSheet.create({
  container: { flex: 1 },
  loadingButton: {
    height: 56,
    borderRadius: 14,
    alignItems: "center",
    justifyContent: "center",
  },
  errorText: {
    color: "#FF6B6B",
    fontSize: 13,
    fontWeight: "600",
    marginTop: 12,
  },
  flex: { flex: 1 },
  header: { paddingHorizontal: 24, paddingTop: 4 },
  backButton: {
    width: 36,
    height: 36,
    borderRadius: 18,
    alignItems: "center",
    justifyContent: "center",
  },
  backLabel: { fontSize: 17, fontWeight: "600" },
  scrollContent: { flexGrow: 1, paddingHorizontal: 24, paddingTop: 36 },
  title: {
    fontSize: 28,
    fontWeight: "700",
    lineHeight: 34,
  },
  subtitle: {
    fontSize: 14,
    lineHeight: 20,
    marginTop: 10,
  },
  form: { marginTop: 32 },
  reasonBox: {
    marginTop: 20,
    borderRadius: 14,
    borderWidth: 1,
    paddingHorizontal: 14,
    paddingVertical: 12,
  },
  reasonText: { fontSize: 13, lineHeight: 19, fontWeight: "600" },
  fieldFont: { fontSize: 16, fontWeight: "600" },
  gap: { height: 12 },
  forgotRow: { alignSelf: "flex-end", marginTop: 14 },
  forgotLabel: { fontSize: 12, fontWeight: "600" },
  dividerRow: {
    flexDirection: "row",
    alignItems: "center",
    marginVertical: 22,
  },
  dividerLine: {
    flex: 1,
    height: StyleSheet.hairlineWidth,
  },
  dividerLabel: { fontSize: 12, marginHorizontal: 12 },
  footer: { paddingHorizontal: 24, paddingBottom: 8, paddingTop: 8 },
  signupRow: { marginTop: 16, alignItems: "center" },
  signupText: { fontSize: 13 },
  signupLink: { fontWeight: "700" },
});
