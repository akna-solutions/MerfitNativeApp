import { useRouter } from "expo-router";

import { ProfileDetailShell } from "../../../shared/profile/components/ProfileDetailShell";
import { SettingsRow } from "../../../shared/profile/components/SettingsRow";
import { SettingsSection } from "../../../shared/profile/components/SettingsSection";
import { SettingsToggle } from "../../../shared/profile/components/SettingsToggle";
import { useProfile } from "../../../shared/profile/ProfileContext";
import { useTheme } from "../../../shared/theme/ThemeContext";
import { AuthGate } from "../../../shared/auth/AuthGate";

function PrivacyRoute() {
  const { profile, updateProfile } = useProfile();
  const { colors } = useTheme();
  const router = useRouter();

  const setPrivacy = (patch: Partial<typeof profile.privacy>) => {
    updateProfile({ privacy: { ...profile.privacy, ...patch } });
  };

  return (
    <ProfileDetailShell title="Gizlilik">
      <SettingsSection>
        <SettingsToggle
          title="Profili liderlik tablosunda göster"
          subtitle="Diğerleri Anonim yerine adını görür"
          value={profile.privacy.profileVisibleOnLeaderboard}
          onValueChange={(value) =>
            setPrivacy({ profileVisibleOnLeaderboard: value })
          }
        />
        <SettingsToggle
          title="Antrenman istatistiklerini paylaş"
          value={profile.privacy.shareWorkoutStatistics}
          onValueChange={(value) =>
            setPrivacy({ shareWorkoutStatistics: value })
          }
        />
        <SettingsToggle
          title="Kişiselleştirilmiş öneriler"
          value={profile.privacy.personalizedRecommendations}
          onValueChange={(value) =>
            setPrivacy({ personalizedRecommendations: value })
          }
          isLast
        />
      </SettingsSection>
      <SettingsSection title="Hesap">
        <SettingsRow
          icon="trash-outline"
          iconColor={colors.danger}
          title="Hesabı sil"
          subtitle="Hesabını ve kişisel bilgilerini kalıcı olarak sil"
          onPress={() => router.push("/pages/profile/delete-account" as never)}
          isLast
        />
      </SettingsSection>
    </ProfileDetailShell>
  );
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function PrivacyRouteGuarded() {
  return (
    <AuthGate reason="profile" icon="person-outline">
      <PrivacyRoute />
    </AuthGate>
  );
}
