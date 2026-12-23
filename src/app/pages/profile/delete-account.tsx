import { useRouter } from "expo-router";
import { useState } from "react";
import { Alert, Pressable, StyleSheet, Text, View } from "react-native";

import { isApiError, NetworkError } from "../../../services/api/client";
import { AuthGate } from "../../../shared/auth/AuthGate";
import { useAuth } from "../../../shared/auth/AuthContext";
import { DumbbellSpinner } from "../../../shared/motion/DumbbellSpinner";
import { ProfileDetailShell } from "../../../shared/profile/components/ProfileDetailShell";
import { useTheme } from "../../../shared/theme/ThemeContext";

const DELETED_ITEMS = [
  "Ad, soyad, kullanıcı adı, e-posta, telefon ve profil fotoğrafın",
  "Google veya Apple ile giriş bağlantıların",
  "Kayıtlı adreslerin, sepetin ve favorilerin",
  "Bildirim izinlerin ve tüm cihazlardaki oturumların",
];

/**
 * Hesap silme (App Store 5.1.1(v)): kullanici hesabini uygulama icinden kalici olarak siler. Onaydan sonra
 * DELETE /api/profile cagrilir, oturum kapanir ve ana sayfaya donulur.
 */
function DeleteAccountRoute() {
  const router = useRouter();
  const { colors } = useTheme();
  const { deleteAccount } = useAuth();
  const [isDeleting, setIsDeleting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const runDelete = async () => {
    setErrorMessage(null);
    setIsDeleting(true);
    try {
      await deleteAccount();
      router.replace("/pages/dashboard" as never);
      Alert.alert("Hesabın silindi", "MB Fit hesabın ve kişisel bilgilerin silindi.");
    } catch (error) {
      console.error("Hesap silme hatası:", error);
      setErrorMessage(
        error instanceof NetworkError
          ? "Sunucuya ulaşılamadı. İnternet bağlantını kontrol edip tekrar dene."
          : isApiError(error)
            ? error.message
            : "Hesabın silinemedi. Lütfen tekrar dene.",
      );
    } finally {
      setIsDeleting(false);
    }
  };

  const confirmDelete = () => {
    Alert.alert(
      "Hesabın kalıcı olarak silinsin mi?",
      "Bu işlem geri alınamaz. Aynı e-postayla daha sonra yeniden kayıt olabilirsin ama verilerin geri gelmez.",
      [
        { text: "Vazgeç", style: "cancel" },
        { text: "Hesabımı sil", style: "destructive", onPress: () => void runDelete() },
      ],
    );
  };

  return (
    <ProfileDetailShell title="Hesabı Sil">
      <Text style={[styles.lead, { color: colors.text }]}>
        Hesabını silersen MB Fit'e bu hesapla bir daha giriş yapamazsın. Şunlar kalıcı olarak silinir:
      </Text>
      <View style={styles.list}>
        {DELETED_ITEMS.map((item) => (
          <Text key={item} style={[styles.item, { color: colors.textSecondary }]}>
            •  {item}
          </Text>
        ))}
      </View>
      <Text style={[styles.note, { color: colors.textSecondary }]}>
        Antrenman, beslenme ve ilerleme kayıtların seninle ilişkisi kaldırılarak anonim hale getirilir. Verilen
        siparişlerin kayıtları yasal saklama süresi boyunca kimliğinle eşleştirilmeden tutulur. Aktif bir aboneliğin
        varsa, ücretlendirmenin durması için onu App Store abonelik ayarlarından ayrıca iptal etmelisin.
      </Text>

      {errorMessage ? <Text style={[styles.error, { color: colors.danger }]}>{errorMessage}</Text> : null}

      <Pressable
        onPress={confirmDelete}
        disabled={isDeleting}
        accessibilityRole="button"
        accessibilityState={{ disabled: isDeleting, busy: isDeleting }}
        style={[styles.button, { backgroundColor: colors.danger }]}
      >
        {isDeleting ? <DumbbellSpinner color="#FFFFFF" /> : <Text style={styles.buttonLabel}>Hesabımı kalıcı olarak sil</Text>}
      </Pressable>
    </ProfileDetailShell>
  );
}

export default function DeleteAccountRouteGuarded() {
  return (
    <AuthGate reason="profile" icon="person-outline">
      <DeleteAccountRoute />
    </AuthGate>
  );
}

const styles = StyleSheet.create({
  lead: { fontSize: 15, lineHeight: 22, fontWeight: "600" },
  list: { marginTop: 12, gap: 6 },
  item: { fontSize: 14, lineHeight: 20 },
  note: { marginTop: 16, fontSize: 13, lineHeight: 19 },
  error: { marginTop: 16, fontSize: 13, lineHeight: 18 },
  button: { marginTop: 24, height: 54, borderRadius: 14, alignItems: "center", justifyContent: "center" },
  buttonLabel: { color: "#FFFFFF", fontSize: 16, fontWeight: "700" },
});
