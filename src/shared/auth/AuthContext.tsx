import {
  createContext,
  ReactNode,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";

import * as authApi from "../../services/api/auth";
import { getStoredTokens } from "../../services/api/tokenStorage";
import {
  AppleRegisterRequest,
  AppleSignInRequest,
  AuthResponse,
  GoogleRegisterRequest,
  GoogleSignInResponse,
  LoginRequest,
  RegisterRequest,
} from "../../services/api/types";
import { deactivateStoredPushToken } from "../notifications/pushRegistration";
import { signOutFromGoogle } from "./googleSignIn";
import { clearPendingGoogleSignup } from "./pendingGoogleSignup";

/**
 * Uygulamanin merkezi oturum durumu:
 * - "loading": saklanan token kontrol ediliyor (acilis ekrani bu sirada acik kalir, ekran gecisi olmaz).
 * - "signedIn": uye (authenticated); tum ozellikler acik.
 * - "signedOut": misafir (guest); uygulama yine kullanilir, yalnizca uyelik isteyen ozellikler giris ister
 *   (bkz. shared/auth/access.ts - useRequireAuth, AuthGate).
 */
export type AuthStatus = "loading" | "signedIn" | "signedOut";

type AuthContextValue = {
  status: AuthStatus;
  /** status === "signedIn" */
  isAuthenticated: boolean;
  /** status === "signedOut": giris yapmamis misafir kullanici. */
  isGuest: boolean;
  userName: string | null;
  /** Backend AuthResponse.Username - "@" ONEKI ICERMEZ (bkz. services/api/types.ts). */
  username: string | null;
  /** Giris/kayit yanitindaki e-posta; uygulama soguk acildiysa null (bkz. ProfileContext). */
  email: string | null;
  /**
   * Giris/kayit yanitindaki e-posta dogrulama durumu. Uygulama kayitli token ile soguk acildiysa
   * null'dur; o durumda profil (GET /api/profile emailConfirmed) esas alinir.
   */
  emailConfirmed: boolean | null;
  /** Dogrulama kodu basariyla girildiginde cagrilir. */
  markEmailConfirmed: () => void;
  login: (request: LoginRequest) => Promise<AuthResponse>;
  register: (request: RegisterRequest) => Promise<AuthResponse>;
  /**
   * Google ID token'i ile giris. Hesap varsa oturum acilir (sonucta auth dolu); yoksa registrationRequired=true
   * doner ve oturum acilmaz (bkz. useGoogleSignIn, onboarding).
   */
  googleSignIn: (idToken: string) => Promise<GoogleSignInResponse>;
  /** Onboarding'in son adimi, Google ile: parolasiz hesap olusturur (veya var olan hesapla giris yapar). */
  googleRegister: (request: GoogleRegisterRequest) => Promise<AuthResponse>;
  /** Apple identity token'i ile giris (iOS). Yanit googleSignIn ile ayni bicimdedir. */
  appleSignIn: (request: AppleSignInRequest) => Promise<GoogleSignInResponse>;
  /** Onboarding'in son adimi, Apple ile. */
  appleRegister: (request: AppleRegisterRequest) => Promise<AuthResponse>;
  logout: () => Promise<void>;
  /**
   * Hesabi kalici olarak siler (DELETE /api/profile) ve cihazdaki oturumu kapatir. Sunucu hatasinda istisna
   * firlatir ve oturum acik kalir.
   */
  deleteAccount: () => Promise<void>;
  /** 401 gibi durumlarda (bkz. services/api/client.ts) token'lar client tarafinda temizlendiginde cagirilir. */
  forceSignOut: () => void;
  /**
   * Her login/register/logout'ta artar. Status zaten "signedIn" iken (orn. suresi dolmus token ile
   * acilip tekrar giris yapildiginda) status degismedigi icin, kullaniciya bagli veriyi yukleyen
   * provider'lar (bkz. ProfileContext) bu sayaci da dinleyerek yeni oturumun verisini ceker.
   */
  sessionVersion: number;
};

const AuthContext = createContext<AuthContextValue | null>(null);

/**
 * Oturum durumunu uygulama kokunde (bkz. _layout.tsx) tutar; boylece Dashboard/Workouts
 * gibi ekranlar aninda "hangi kullanici giris yapmis" bilgisine erisebilir. Token yoksa veya
 * gecersizse uygulama misafir moduna gecer; kullanici login ekranina zorlanmaz.
 */
export function AuthProvider({ children }: { children: ReactNode }) {
  const [status, setStatus] = useState<AuthStatus>("loading");
  const [userName, setUserName] = useState<string | null>(null);
  const [username, setUsername] = useState<string | null>(null);
  const [email, setEmail] = useState<string | null>(null);
  const [emailConfirmed, setEmailConfirmed] = useState<boolean | null>(null);
  const [sessionVersion, setSessionVersion] = useState(0);
  const bumpSession = useCallback(() => setSessionVersion((v) => v + 1), []);

  useEffect(() => {
    let isMounted = true;
    getStoredTokens().then((tokens) => {
      if (!isMounted) return;
      setStatus(tokens ? "signedIn" : "signedOut");
    });
    return () => {
      isMounted = false;
    };
  }, []);

  const applySession = useCallback((result: AuthResponse) => {
    setUserName(result.name || result.email);
    setUsername(result.username || null);
    setEmail(result.email || null);
    setEmailConfirmed(typeof result.emailConfirmed === "boolean" ? result.emailConfirmed : null);
    setStatus("signedIn");
    bumpSession();
  }, [bumpSession]);

  const login = useCallback(async (request: LoginRequest) => {
    const result = await authApi.login(request);
    applySession(result);
    return result;
  }, [applySession]);

  const register = useCallback(async (request: RegisterRequest) => {
    const result = await authApi.register(request);
    applySession(result);
    return result;
  }, [applySession]);

  const googleSignIn = useCallback(async (idToken: string) => {
    const result = await authApi.googleSignIn(idToken);
    if (result.auth) {
      applySession(result.auth);
    }
    return result;
  }, [applySession]);

  const googleRegister = useCallback(async (request: GoogleRegisterRequest) => {
    const result = await authApi.googleRegister(request);
    clearPendingGoogleSignup();
    applySession(result);
    return result;
  }, [applySession]);

  const appleSignIn = useCallback(async (request: AppleSignInRequest) => {
    const result = await authApi.appleSignIn(request);
    if (result.auth) {
      applySession(result.auth);
    }
    return result;
  }, [applySession]);

  const appleRegister = useCallback(async (request: AppleRegisterRequest) => {
    const result = await authApi.appleRegister(request);
    clearPendingGoogleSignup();
    applySession(result);
    return result;
  }, [applySession]);

  const markEmailConfirmed = useCallback(() => setEmailConfirmed(true), []);

  const logout = useCallback(async () => {
    // Token'lar silinmeden once bu cihazin push kaydi pasiflestirilir (kimlik dogrulamali istek);
    // backend'e ulasilamazsa cikis yine de tamamlanir.
    await deactivateStoredPushToken("Logout");
    await authApi.logout();
    // Cihazdaki Google oturumu da kapatilir; bir sonraki "Google ile devam et" hesap seciciyi yeniden gosterir.
    await signOutFromGoogle();
    clearPendingGoogleSignup();
    setUserName(null);
    setUsername(null);
    setEmail(null);
    setEmailConfirmed(null);
    setStatus("signedOut");
    bumpSession();
  }, [bumpSession]);

  const deleteAccount = useCallback(async () => {
    // Sunucu hesabi silerken bu kullanicinin tum cihaz kayitlarini da kaldirir; once istek, sonra yerel temizlik.
    await authApi.deleteAccount();
    await signOutFromGoogle();
    clearPendingGoogleSignup();
    setUserName(null);
    setUsername(null);
    setEmail(null);
    setEmailConfirmed(null);
    setStatus("signedOut");
    bumpSession();
  }, [bumpSession]);

  const statusRef = useRef(status);
  statusRef.current = status;

  const forceSignOut = useCallback(() => {
    // Misafir zaten oturumsuzdur: herkese acik bir istek 401 donse bile oturum surumu artirilmaz; aksi halde
    // sessionVersion'i dinleyen provider'lar (bkz. StoreContext) yeniden yukleyip donguye girebilirdi.
    if (statusRef.current === "signedOut") return;
    setUserName(null);
    setUsername(null);
    setEmail(null);
    setEmailConfirmed(null);
    setStatus("signedOut");
    bumpSession();
  }, [bumpSession]);

  const value = useMemo(
    () => ({
      status, isAuthenticated: status === "signedIn", isGuest: status === "signedOut", userName, username, email, emailConfirmed, markEmailConfirmed,
      login, register, googleSignIn, googleRegister, appleSignIn, appleRegister, logout, deleteAccount, forceSignOut, sessionVersion,
    }),
    [status, userName, username, email, emailConfirmed, markEmailConfirmed, login, register, googleSignIn, googleRegister, appleSignIn, appleRegister, logout, deleteAccount, forceSignOut, sessionVersion],
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) {
    throw new Error("useAuth() must be used within an <AuthProvider>");
  }
  return ctx;
}
