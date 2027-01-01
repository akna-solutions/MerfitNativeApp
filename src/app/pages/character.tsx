import { useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";

import { FitnessCharacter } from "../../components/fitness-character";
import { useCharacterAnimation } from "../../hooks/useCharacterAnimation";
import { ProfileDetailShell } from "../../shared/profile/components/ProfileDetailShell";
import { useTheme } from "../../shared/theme/ThemeContext";

/** Karakterin animasyonlarini ve gecislerini denemek icin onizleme ekrani (gelistirme modunda Profil'den acilir). */
export default function CharacterPreviewRoute() {
  const { colors } = useTheme();
  const coach = useCharacterAnimation("idle");
  const [reps, setReps] = useState(0);

  function startSquat() {
    setReps(0);
    coach.setBase("squat");
  }

  const actions = [
    { label: "Bekle", active: coach.animation === "idle", onPress: () => coach.setBase("idle") },
    { label: "Tebrik et", active: coach.animation === "thumbsUp", onPress: () => coach.playOnce("thumbsUp") },
    { label: "Sevin", active: coach.animation === "cheer", onPress: () => coach.playOnce("cheer") },
    { label: "Alkışla", active: coach.animation === "clap", onPress: () => coach.playOnce("clap") },
    { label: "Selam ver", active: coach.animation === "wave", onPress: () => coach.playOnce("wave") },
    { label: "Squat", active: coach.animation === "squat", onPress: startSquat },
  ];

  return (
    <ProfileDetailShell title="MBFit koçu" subtitle="Hareketler arasında geçişi dene.">
      <FitnessCharacter
        {...coach.characterProps}
        style={styles.stage}
        onLoop={(animation) => {
          if (animation === "squat") setReps((count) => count + 1);
        }}
      />
      <View style={styles.actions}>
        {actions.map(({ label, active, onPress }) => (
          <Pressable
            key={label}
            accessibilityRole="button"
            accessibilityState={{ selected: active }}
            onPress={onPress}
            style={[styles.action, { backgroundColor: active ? colors.primary : colors.secondary }]}
          >
            <Text style={styles.actionLabel}>{label}</Text>
          </Pressable>
        ))}
      </View>
      <Text style={[styles.reps, { color: colors.textSecondary }]}>Squat tekrarı: {reps}</Text>
    </ProfileDetailShell>
  );
}

const styles = StyleSheet.create({
  stage: { height: 440, borderRadius: 24 },
  actions: { flexDirection: "row", flexWrap: "wrap", gap: 10, marginTop: 16 },
  action: { flexGrow: 1, flexBasis: "30%", height: 48, borderRadius: 24, alignItems: "center", justifyContent: "center" },
  actionLabel: { color: "#FFFFFF", fontSize: 14, fontWeight: "700" },
  reps: { fontSize: 13, marginTop: 14, textAlign: "center" },
});
