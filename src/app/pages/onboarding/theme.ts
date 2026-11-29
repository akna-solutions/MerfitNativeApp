// Onboarding, (kaldirilan) Welcome ekraninin tasarim dilinin devami. Temel renkler artik burada tutulur;
// login/workouts/dashboard temalari da buradan turer.
const baseColors = {
  background: "#050507",
  electricBlue: "#3E7BFA",
  buttonElectricBlue: "#1d51c0",
  textPrimary: "#FFFFFF",
  textMuted: "rgba(255,255,255,0.62)",
  border: "rgba(255,255,255,0.22)",
} as const;

export const colors = {
  ...baseColors,
  cardBackground: "rgba(255,255,255,0.05)",
  cardBackgroundActive: "rgba(62,123,250,0.12)",
  cardBorderActive: "rgba(62,123,250,0.55)",
  inputBackground: "rgba(255,255,255,0.06)",
  progressTrack: "rgba(255,255,255,0.14)",
  // Floating bottom navigation (referans görseldeki koyu kapsül)
  navBackground: "#0A0C10",
  navInactive: "#8A8F98",
  navActive: "#00A8FF",
} as const;
