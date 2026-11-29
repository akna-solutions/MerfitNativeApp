import { useRouter, type Href } from "expo-router";
import { useCallback } from "react";

import { useAuth } from "./AuthContext";

/**
 * Ozellik bazli erisim kontrolu (misafir modu). Uygulama giris yapmadan kullanilir; yalnizca asagidaki uyelik
 * gerektiren ozelliklere dokunuldugunda Login / Register ekrani, nedenini anlatan kisa bir mesajla acilir.
 *
 * Kullanim:
 *   const requireAuth = useRequireAuth();
 *   onPress={() => requireAuth("nutrition", () => router.navigate("/pages/nutrition"))}
 *
 * Uye kullanicida eylem dogrudan calisir. Misafirde login ekrani acilir; giris (veya kayit) tamamlaninca
 * kullanici `returnTo` ile istedigi ekrana dondurulur. Ekran seviyesinde (deep link vb.) koruma icin AuthGate.
 */
export type AuthReason =
  | "personalWorkout"
  | "workoutPlan"
  | "startWorkout"
  | "workoutHistory"
  | "nutrition"
  | "progress"
  | "ai"
  | "leaderboard"
  | "notifications"
  | "profile"
  | "cart"
  | "order"
  | "orders"
  | "favorites"
  | "addresses"
  | "review"
  | "reviewInteraction"
  | "campaign"
  | "generic";

/** Login / Register ekraninda ve AuthGate'te gosterilen "neden giris yapmaliyim" aciklamalari. */
export const AUTH_REASON_MESSAGES: Record<AuthReason, string> = {
  personalWorkout: "Kişisel antrenman programını oluşturmak için hesabına giriş yapmalısın.",
  workoutPlan: "Sana özel antrenman programını görmek için giriş yap veya ücretsiz hesap oluştur.",
  startWorkout: "Antrenmana başlayıp setlerini ve geçmişini kaydetmek için hesabına giriş yapmalısın.",
  workoutHistory: "Antrenman geçmişini görmek için hesabına giriş yapmalısın.",
  nutrition: "Sana özel beslenme programını görmek için giriş yap veya ücretsiz hesap oluştur.",
  progress: "Gelişimini ve ilerlemeni takip etmek için giriş yap veya ücretsiz hesap oluştur.",
  ai: "Sana özel yapay zekâ önerileri için hesabına giriş yapmalısın.",
  leaderboard: "MB FIT puanını ve sıralamanı görmek için hesabına giriş yapmalısın.",
  notifications: "Bildirimlerini görmek için hesabına giriş yapmalısın.",
  profile: "Profilini, hedeflerini ve ayarlarını görmek için giriş yap veya ücretsiz hesap oluştur.",
  cart: "Ürünleri sepete eklemek için hesabına giriş yapmalısın.",
  order: "Sipariş verebilmek için hesabına giriş yapmalısın.",
  orders: "Siparişlerini görmek için hesabına giriş yapmalısın.",
  favorites: "Ürünleri favorilerine eklemek için hesabına giriş yapmalısın.",
  addresses: "Teslimat adreslerini yönetmek için hesabına giriş yapmalısın.",
  review: "Ürünlere yorum yapabilmek için üye olmalısın.",
  reviewInteraction: "Yorumları değerlendirmek veya bildirmek için üye olmalısın.",
  campaign: "Bu kampanyanın detaylarını görmek için hesabına giriş yapmalısın.",
  generic: "Bu özelliği kullanmak için hesabına giriş yap veya ücretsiz hesap oluştur.",
};

export function isAuthReason(value: unknown): value is AuthReason {
  return typeof value === "string" && Object.prototype.hasOwnProperty.call(AUTH_REASON_MESSAGES, value);
}

export function authReasonMessage(reason: unknown): string | null {
  return isAuthReason(reason) ? AUTH_REASON_MESSAGES[reason] : null;
}

const AUTH_ROUTE_PREFIXES = ["/pages/login", "/pages/onboarding", "/pages/auth", "/pages/welcome"];

/**
 * Giristen sonra donulecek rota yalnizca uygulama ici bir sayfa olabilir; giris/kayit ekranlarinin kendisi veya
 * dis bir adres kabul edilmez (dongu ve acik yonlendirme olmasin).
 */
export function sanitizeReturnTo(value: unknown): string | null {
  if (typeof value !== "string") return null;
  const path = value.trim();
  if (!path.startsWith("/pages/") || path.includes("//") || path.includes("..")) return null;
  if (AUTH_ROUTE_PREFIXES.some((prefix) => path === prefix || path.startsWith(`${prefix}/`) || path.startsWith(`${prefix}?`))) {
    return null;
  }
  return path;
}

export type AuthIntent = { reason?: AuthReason; returnTo?: string | null };

/** Login ekraninin rotasi; neden ve donus adresi parametre olarak tasinir. */
export function loginHref({ reason, returnTo }: AuthIntent = {}): Href {
  const params: Record<string, string> = {};
  if (reason) params.reason = reason;
  const safe = sanitizeReturnTo(returnTo);
  if (safe) params.returnTo = safe;
  return { pathname: "/pages/login", params } as unknown as Href;
}

/** Kayit (onboarding) ekraninin rotasi; login ile ayni neden/donus parametreleri korunur. */
export function registerHref({ reason, returnTo }: AuthIntent = {}): Href {
  const params: Record<string, string> = {};
  if (reason) params.reason = reason;
  const safe = sanitizeReturnTo(returnTo);
  if (safe) params.returnTo = safe;
  return { pathname: "/pages/onboarding", params } as unknown as Href;
}

export type RequireAuth = (reason: AuthReason, action: () => void, options?: { returnTo?: string | null }) => void;

/**
 * Uyelik gerektiren bir eylemi sarar. Uye: eylem hemen calisir. Misafir: Login ekrani acilir (eylem calismaz).
 * Oturum kontrolu henuz bitmediyse (acilis) hicbir sey yapilmaz; acilis ekrani zaten bu sirada aciktir.
 */
export function useRequireAuth(): RequireAuth {
  const router = useRouter();
  const { status } = useAuth();
  return useCallback<RequireAuth>(
    (reason, action, options) => {
      if (status === "signedIn") {
        action();
        return;
      }
      if (status === "loading") return;
      router.push(loginHref({ reason, returnTo: options?.returnTo }));
    },
    [router, status],
  );
}
