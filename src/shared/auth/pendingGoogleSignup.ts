import type { GoogleProfile } from "../../services/api/types";

/**
 * Google veya Apple ile giris denendi ama hesap yoksa: kullanici onboarding'i doldururken Google kimligi bellekte tutulur
 * (diske yazilmaz). Onboarding'in son adiminda POST /api/auth/google/register bu token'la cagrilir.
 */
export type PendingGoogleSignup = {
  /** Hangi saglayiciyla kayit olunuyor; verilmezse Google. */
  provider?: "google" | "apple";
  /** Google ID token'i veya Apple identity token'i. */
  idToken: string;
  profile: GoogleProfile;
  /** Apple: token'in alindigi an (ms). Apple token'i ~10 dk gecerli oldugu icin kayitta yas kontrol edilir. */
  issuedAt?: number;
};

let pending: PendingGoogleSignup | null = null;

export function setPendingGoogleSignup(value: PendingGoogleSignup): void {
  pending = value;
}

export function getPendingGoogleSignup(): PendingGoogleSignup | null {
  return pending;
}

export function clearPendingGoogleSignup(): void {
  pending = null;
}
