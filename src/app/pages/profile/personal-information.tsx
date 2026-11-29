import { useRouter } from "expo-router";
import { useEffect, useState } from "react";
import { StyleSheet, Text, View } from "react-native";

import { ProfileDetailShell } from "../../../shared/profile/components/ProfileDetailShell";
import { useProfile } from "../../../shared/profile/ProfileContext";
import { Gender, GENDER_OPTIONS } from "../../../shared/profile/types";
import { OnboardingButton } from "../onboarding/components/OnboardingButton";
import { OnboardingInput } from "../onboarding/components/OnboardingInput";
import { OnboardingOption } from "../onboarding/components/OnboardingOption";
import { useTheme } from "../../../shared/theme/ThemeContext";
import { AuthGate } from "../../../shared/auth/AuthGate";

function PersonalInformationRoute() {
  const router = useRouter();
  const { profile, updateProfile, isLoading } = useProfile();
  const { colors } = useTheme();

  const [firstName, setFirstName] = useState(profile.firstName);
  const [age, setAge] = useState(profile.age > 0 ? `${profile.age}` : "");
  const [gender, setGender] = useState<Gender>(profile.gender);

  // bkz. edit.tsx - ekran, gercek profil yuklenmeden once mount olduysa formu gercek verilerle
  // senkronize eder (aksi halde bos/varsayilan degerler sessizce kaydedilebilir).
  useEffect(() => {
    if (isLoading) return;
    setFirstName(profile.firstName);
    setAge(profile.age > 0 ? `${profile.age}` : "");
    setGender(profile.gender);
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isLoading]);

  const handleSave = () => {
    const parsedAge = parseInt(age, 10);
    updateProfile({
      firstName,
      ...(parsedAge > 0 && parsedAge !== profile.age ? { age: parsedAge } : {}),
      gender,
    });
    router.back();
  };

  return (
    <ProfileDetailShell
      title="Kişisel Bilgiler"
      footer={<OnboardingButton label="Değişiklikleri Kaydet" onPress={handleSave} />}
    >
      <Text style={[styles.label, { color: colors.textSecondary }]}>Ad</Text>
      <OnboardingInput
        value={firstName}
        onChangeText={setFirstName}
        style={styles.input}
      />

      <Text style={[styles.label, styles.gapTop, { color: colors.textSecondary }]}>Yaş</Text>
      <OnboardingInput
        value={age}
        onChangeText={(text) => setAge(text.replace(/[^0-9]/g, "").slice(0, 3))}
        keyboardType="number-pad"
        style={styles.input}
      />

      <Text style={[styles.label, styles.gapTop, { color: colors.textSecondary }]}>Cinsiyet</Text>
      <View>
        {GENDER_OPTIONS.map((option) => (
          <OnboardingOption
            key={option}
            label={option}
            selected={gender === option}
            onPress={() => setGender(option)}
          />
        ))}
      </View>
    </ProfileDetailShell>
  );
}

const styles = StyleSheet.create({
  label: {
    fontSize: 11,
    fontWeight: "600",
    marginBottom: 8,
  },
  gapTop: { marginTop: 20 },
  input: { fontSize: 15, fontWeight: "600" },
});

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function PersonalInformationRouteGuarded() {
  return (
    <AuthGate reason="profile" icon="person-outline">
      <PersonalInformationRoute />
    </AuthGate>
  );
}
