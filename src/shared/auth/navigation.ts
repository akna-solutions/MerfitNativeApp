import { ImperativeRouter, type Href } from "expo-router";

import { sanitizeReturnTo } from "./access";

import type { InitialCodeState } from "./components/EmailCodeVerification";

type AuthRouter = Pick<ImperativeRouter, "canDismiss" | "dismissAll" | "replace" | "push">;

/** Alt navbar'daki sekme rotalari (bkz. app/pages/(tabs)); bunlara replace ile gecilir, ustune ekran eklenmez. */
const TAB_ROUTES = new Set([
  "/pages/dashboard",
  "/pages/workouts",
  "/pages/nutrition",
  "/pages/store",
  "/pages/store-categories",
  "/pages/store-cart",
  "/pages/store-profile",
  "/pages/progress",
  "/pages/profile",
]);

function isTabRoute(path: string) {
  return TAB_ROUTES.has(path.split("?")[0]);
}

type AfterAuthOptions = {
  shoppingOnly?: boolean;
  /**
   * Misafirin giristen once acmak istedigi sayfa (bkz. access.ts - useRequireAuth/AuthGate). Verildiginde kullanici
   * ana sayfa yerine oraya doner.
   */
  returnTo?: string | null;
  /**
   * true: cagiran ekranin altindaki gecmis zaten temizlendi (orn. e-posta dogrulama ekrani). Sekme olmayan bir hedefe
   * donerken altina uygun ana sekme konur; boylece hedef ekrandaki geri tusu uygulamanin icinde kalir.
   */
  stackCleared?: boolean;
};

/**
 * Giris/kayit sonrasi ana sayfaya gecer ve gecmisteki login/onboarding ekranlarini stack'ten atar; boylece geri tusu
 * kullaniciyi tekrar giris ekranina dondurmez. Yalnizca alisveris icin kayit olmus kullanici (shoppingOnly) MB Shop'a
 * gider; MB Fit'i actiginda once fitness profilini tamamlar (bkz. FitnessProfileGate).
 *
 * Misafir uyelik isteyen bir ozellikten geldiyse (returnTo) giris ekrani o ozellikle degistirilir; altta misafirin
 * geldigi ekran kalir.
 */
export function goToDashboardAfterAuth(router: AuthRouter, options: AfterAuthOptions = {}) {
  const returnTo = sanitizeReturnTo(options.returnTo);
  const home = options.shoppingOnly ? "/pages/store" : "/pages/dashboard";

  if (returnTo && !options.stackCleared) {
    router.replace(returnTo as Href);
    return;
  }

  if (router.canDismiss()) router.dismissAll();
  if (!returnTo) {
    router.replace(home);
    return;
  }
  if (isTabRoute(returnTo)) {
    router.replace(returnTo as Href);
    return;
  }
  router.replace(returnTo.startsWith("/pages/store") ? "/pages/store" : home);
  router.push(returnTo as Href);
}

/**
 * Dogrulanmamis e-postayla giris/kayittan sonra kod ekranini acar (ayni stack temizligiyle).
 * E-posta dogrulanmadan uygulamaya gecilemez (bkz. EmailVerificationGate).
 */
export function goToEmailVerificationAfterAuth(
  router: AuthRouter,
  options: {
    codeState?: InitialCodeState;
    fromRegistration?: boolean;
    name?: string;
    shoppingOnly?: boolean;
    /** Dogrulamadan sonra donulecek sayfa (bkz. goToDashboardAfterAuth). */
    returnTo?: string | null;
  } = {},
) {
  if (router.canDismiss()) router.dismissAll();
  router.replace({
    pathname: "/pages/auth/verify-email",
    params: {
      code: options.codeState ?? "notSent",
      ...(options.fromRegistration ? { from: "register", name: options.name ?? "" } : {}),
      ...(options.shoppingOnly ? { shop: "1" } : {}),
      ...(sanitizeReturnTo(options.returnTo) ? { returnTo: sanitizeReturnTo(options.returnTo) as string } : {}),
    },
  });
}
