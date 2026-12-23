import { Platform } from "react-native";

/**
 * Sign in with Apple (yalnizca iOS). App Store kurali 4.8: Google ile giris sunan uygulama esdeger bir gizlilik
 * secenegi de sunmalidir; bu Apple ile giristir.
 *
 * Identity token'in "aud" alani uygulamanin bundle id'sidir (online.mbfit.app); backend AppleAuth:ClientIds ile
 * dogrular. Apple ad/soyadi yalnizca ilk yetkilendirmede verir, e-posta "E-postami gizle" secilirse
 * privaterelay.appleid.com adresidir. Token ~10 dakika gecerlidir.
 */
export const APPLE_UNAVAILABLE_MESSAGE = "Apple ile giriş bu cihazda kullanılamıyor.";

/** Kullaniciya gosterilebilecek mesajla Apple ile giris hatasi. */
export class AppleSignInError extends Error {
  constructor(message: string) {
    super(message);
    this.name = "AppleSignInError";
    Object.setPrototypeOf(this, AppleSignInError.prototype);
  }
}

export type AppleCredential = {
  identityToken: string;
  firstName: string | null;
  lastName: string | null;
  /** Token'in alindigi an (ms); kayit uzun surerse yenisi istenir. */
  issuedAt: number;
};

/** Apple identity token'inin guvenle kullanilabilecegi sure (gercek omur ~10 dk). */
export const APPLE_TOKEN_MAX_AGE_MS = 8 * 60 * 1000;

type AppleAuthModule = typeof import("expo-apple-authentication");

let cachedModule: AppleAuthModule | null | undefined;

function loadModule(): AppleAuthModule | null {
  if (Platform.OS !== "ios") return null;
  if (cachedModule === undefined) {
    try {
      cachedModule = require("expo-apple-authentication") as AppleAuthModule;
    } catch (error) {
      console.warn("expo-apple-authentication yuklenemedi:", error);
      cachedModule = null;
    }
  }
  return cachedModule;
}

/** Bu cihazda Apple ile giris gosterilebilir mi (iOS 13+ ve yerel modul mevcut). */
export async function isAppleSignInAvailable(): Promise<boolean> {
  const module = loadModule();
  if (!module) return false;
  try {
    return await module.isAvailableAsync();
  } catch {
    return false;
  }
}

function isCancel(error: unknown): boolean {
  return typeof error === "object" && error !== null && (error as { code?: string }).code === "ERR_REQUEST_CANCELED";
}

/**
 * Apple'in yerel giris sayfasini acar. Kullanici vazgecerse null doner.
 * @throws AppleSignInError Apple ile giris kullanilamiyorsa veya token alinamadiysa.
 */
export async function requestAppleCredential(): Promise<AppleCredential | null> {
  const module = loadModule();
  if (!module) {
    throw new AppleSignInError(APPLE_UNAVAILABLE_MESSAGE);
  }

  try {
    const credential = await module.signInAsync({
      requestedScopes: [
        module.AppleAuthenticationScope.FULL_NAME,
        module.AppleAuthenticationScope.EMAIL,
      ],
    });
    if (!credential.identityToken) {
      throw new AppleSignInError("Apple ile giriş yapılamadı. Lütfen tekrar dene.");
    }
    return {
      identityToken: credential.identityToken,
      firstName: credential.fullName?.givenName?.trim() || null,
      lastName: credential.fullName?.familyName?.trim() || null,
      issuedAt: Date.now(),
    };
  } catch (error) {
    if (isCancel(error)) return null;
    if (error instanceof AppleSignInError) throw error;
    console.warn("Apple ile giris hatasi:", error);
    throw new AppleSignInError("Apple ile giriş yapılamadı. Lütfen tekrar dene.");
  }
}
