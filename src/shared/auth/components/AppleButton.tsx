import { useEffect, useState } from "react";
import { Platform, StyleSheet, View } from "react-native";

import { DumbbellSpinner } from "../../motion/DumbbellSpinner";
import { useTheme } from "../../theme/ThemeContext";
import { isAppleSignInAvailable } from "../appleSignIn";

type Props = {
  onPress: () => void;
  loading?: boolean;
  disabled?: boolean;
};

/**
 * "Apple ile devam et" butonu. Apple'in tasarim kurallari geregi sistemin yerel butonu kullanilir (tema ile
 * siyah/beyaz). Altina 12 px bosluk birakir. Yalnizca iOS'ta ve Apple ile giris kullanilabiliyorsa gorunur; diger durumlarda hicbir sey cizmez.
 */
export function AppleButton({ onPress, loading = false, disabled = false }: Props) {
  const { colors, isDark } = useTheme();
  const [available, setAvailable] = useState(false);

  useEffect(() => {
    let mounted = true;
    isAppleSignInAvailable().then((value) => {
      if (mounted) setAvailable(value);
    });
    return () => {
      mounted = false;
    };
  }, []);

  if (Platform.OS !== "ios" || !available) return null;

  if (loading) {
    return (
      <View style={[styles.button, styles.loading, styles.spacing, { borderColor: colors.border }]}>
        <DumbbellSpinner color={colors.text} />
      </View>
    );
  }

  const Apple = require("expo-apple-authentication") as typeof import("expo-apple-authentication");
  return (
    <View pointerEvents={disabled ? "none" : "auto"} style={[styles.spacing, disabled ? styles.disabled : null]}>
      <Apple.AppleAuthenticationButton
        buttonType={Apple.AppleAuthenticationButtonType.CONTINUE}
        buttonStyle={isDark ? Apple.AppleAuthenticationButtonStyle.WHITE : Apple.AppleAuthenticationButtonStyle.BLACK}
        cornerRadius={14}
        style={styles.button}
        onPress={onPress}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  button: { height: 56, width: "100%" },
  loading: { alignItems: "center", justifyContent: "center", borderWidth: 1, borderRadius: 14 },
  disabled: { opacity: 0.5 },
  // Altindaki Google butonuyla arasindaki bosluk; buton gorunmediginde (Android) bosluk da olusmaz.
  spacing: { marginBottom: 12 },
});
