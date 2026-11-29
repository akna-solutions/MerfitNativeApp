import { View } from "react-native";

import { useAuth } from "../../../shared/auth/AuthContext";
import { FitnessProfileGate } from "../../../shared/profile/FitnessProfileGate";
import { useTheme } from "../../../shared/theme/ThemeContext";
import { DashboardScreen } from "../dashboard/DashboardScreen";
import { GuestHomeScreen } from "../dashboard/GuestHomeScreen";

/**
 * Ana sayfa. Uye kullanici kisisel ana sayfayi (DashboardScreen) gorur; giris yapmamis kullanici ayni sekmede herkese
 * acik iceriklerden olusan misafir ana sayfasini (GuestHomeScreen) gorur. Oturum kontrolu surerken acilis ekrani
 * zaten acik oldugundan burada yalnizca bos arka plan cizilir; istek atilmaz.
 */
export default function DashboardTab() {
  const { status } = useAuth();
  const { colors } = useTheme();

  if (status === "loading") return <View style={{ flex: 1, backgroundColor: colors.background }} />;
  if (status === "signedOut") return <GuestHomeScreen />;

  return (
    <FitnessProfileGate>
      <DashboardScreen />
    </FitnessProfileGate>
  );
}
