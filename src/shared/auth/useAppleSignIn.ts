import { useRouter } from "expo-router";
import { useCallback, useState } from "react";

import { isApiError, NetworkError } from "../../services/api/client";
import type { GoogleProfile } from "../../services/api/types";
import { AppleSignInError, requestAppleCredential } from "./appleSignIn";
import { useAuth } from "./AuthContext";
import { goToDashboardAfterAuth, goToEmailVerificationAfterAuth } from "./navigation";
import { setPendingGoogleSignup } from "./pendingGoogleSignup";

export type AppleSignInOutcome =
  | { type: "signedIn" }
  | { type: "registrationRequired"; identityToken: string; profile: GoogleProfile; issuedAt: number }
  | { type: "cancelled" }
  | { type: "failed" };

/** Apple akisindaki hatalari kullaniciya gosterilecek mesaja cevirir. */
export function appleErrorMessage(error: unknown): string {
  if (error instanceof AppleSignInError) return error.message;
  if (isApiError(error)) return error.message;
  if (error instanceof NetworkError) {
    return "Sunucuya ulaşılamadı. İnternet bağlantınızı veya backend adresini kontrol edin.";
  }
  return "Apple ile giriş yapılamadı. Lütfen tekrar dene.";
}

/**
 * "Apple ile giris yap" butonlari (giris ekrani ve onboarding'in hesap adimi) icin ortak akis; Google akisinin
 * (bkz. useGoogleSignIn) aynisidir: Apple giris sayfasi -> POST /api/auth/apple.
 * - Hesap varsa oturum acilir ve kullanici ana sayfaya (e-posta dogrulanmamissa kod ekranina) gecer.
 * - Hesap yoksa Apple kimligi bellekte saklanir (provider: "apple") ve sonuc cagirana doner.
 */
export function useAppleSignIn(options: { returnTo?: string | null } = {}) {
  const router = useRouter();
  const returnTo = options.returnTo ?? null;
  const { appleSignIn } = useAuth();
  const [isLoading, setIsLoading] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const start = useCallback(async (): Promise<AppleSignInOutcome> => {
    setErrorMessage(null);
    setIsLoading(true);
    try {
      const credential = await requestAppleCredential();
      if (!credential) {
        return { type: "cancelled" };
      }

      const result = await appleSignIn({
        identityToken: credential.identityToken,
        firstName: credential.firstName,
        lastName: credential.lastName,
      });
      if (result.auth) {
        const shoppingOnly = result.auth.fitnessProfileCompleted === false;
        if (result.auth.emailConfirmed === false) {
          goToEmailVerificationAfterAuth(router, { shoppingOnly, returnTo });
        } else {
          goToDashboardAfterAuth(router, { shoppingOnly, returnTo });
        }
        return { type: "signedIn" };
      }

      const profile: GoogleProfile = result.profile ?? {
        email: "",
        firstName: credential.firstName,
        lastName: credential.lastName,
      };
      setPendingGoogleSignup({ provider: "apple", idToken: credential.identityToken, profile, issuedAt: credential.issuedAt });
      return { type: "registrationRequired", identityToken: credential.identityToken, profile, issuedAt: credential.issuedAt };
    } catch (error) {
      console.error("Apple ile giriş hatası:", error);
      setErrorMessage(appleErrorMessage(error));
      return { type: "failed" };
    } finally {
      setIsLoading(false);
    }
  }, [appleSignIn, router, returnTo]);

  return { start, isLoading, errorMessage, setErrorMessage };
}
