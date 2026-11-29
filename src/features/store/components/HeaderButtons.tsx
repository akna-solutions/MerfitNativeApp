import { Ionicons } from "@expo/vector-icons";
import { useFocusEffect, useRouter } from "expo-router";
import { useCallback, useState } from "react";
import { Pressable, StyleSheet, Text, View } from "react-native";

import { getUnreadNotificationCount } from "../../../services/api/notifications";

import { useRequireAuth } from "../../../shared/auth/access";
import { useAuth } from "../../../shared/auth/AuthContext";
import { useNavigationGuard } from "../../../shared/navigation/useNavigationGuard";
import { useTheme } from "../../../shared/theme/ThemeContext";
import { useCart, useFavorites } from "../hooks";
import { storeRoutes } from "../navigation";

function Badge({ count, testID }: { count: number; testID: string }) {
  const { colors } = useTheme();
  if (count <= 0) return null;
  return (
    <View style={[styles.badge, { backgroundColor: colors.primary }]} testID={testID}>
      <Text style={styles.badgeText}>{count > 99 ? "99+" : count}</Text>
    </View>
  );
}

export function CartButton() {
  const router = useRouter();
  const guard = useNavigationGuard();
  const { colors } = useTheme();
  const { totals } = useCart();
  // Sepet uyelere ozeldir: misafirde nedenini anlatan giris ekrani acilir, giristen sonra sepete gidilir.
  const requireAuth = useRequireAuth();
  return (
    <Pressable
      testID="cart-button"
      onPress={guard(() => requireAuth("cart", () => router.push(storeRoutes.cart()), { returnTo: "/pages/store/cart" }))}
      hitSlop={8}
      accessibilityRole="button"
      accessibilityLabel={totals.itemCount > 0 ? `Sepet, ${totals.itemCount} ürün` : "Sepet"}
      style={[styles.button, { backgroundColor: colors.inputBackground, borderColor: colors.border }]}
    >
      <Ionicons name="cart-outline" size={20} color={colors.text} />
      <Badge count={totals.itemCount} testID="cart-badge" />
    </Pressable>
  );
}

/** Store ana sayfasinin sag ustunde: MB Shop tarafindaki profil ekranini (Siparislerim, Adreslerim...) acar. */
export function StoreProfileButton() {
  const router = useRouter();
  const guard = useNavigationGuard();
  const requireAuth = useRequireAuth();
  const { colors } = useTheme();
  return (
    <Pressable
      testID="store-profile-button"
      onPress={guard(() =>
        requireAuth("profile", () => router.navigate(storeRoutes.profile()), { returnTo: "/pages/store-profile" }),
      )}
      hitSlop={8}
      accessibilityRole="button"
      accessibilityLabel="Profilim"
      accessibilityHint="Profilini, siparişlerini ve adreslerini açar"
      style={[styles.button, { backgroundColor: colors.inputBackground, borderColor: colors.border }]}
    >
      <Ionicons name="person-outline" size={20} color={colors.text} />
    </Pressable>
  );
}

/** MB Shop bildirim kutusu (MB FIT bildirimlerinden ayri); okunmamis MB Shop bildirimi sayisi rozet olarak gosterilir. */
export function StoreNotificationsButton() {
  const router = useRouter();
  const guard = useNavigationGuard();
  const { colors } = useTheme();
  const [unread, setUnread] = useState(0);
  const { status } = useAuth();
  const signedIn = status === "signedIn";
  const requireAuth = useRequireAuth();

  useFocusEffect(
    useCallback(() => {
      // Bildirimler kullaniciya ozeldir; misafirde sayi istenmez.
      if (!signedIn) {
        setUnread(0);
        return undefined;
      }
      const controller = new AbortController();
      getUnreadNotificationCount(undefined, controller.signal, "mbshop")
        .then(setUnread)
        .catch(() => {
          // Sayi alinamazsa zil rozetsiz gosterilir.
        });
      return () => controller.abort();
    }, [signedIn]),
  );

  return (
    <Pressable
      testID="store-notifications-button"
      onPress={guard(() =>
        requireAuth("notifications", () => router.push(storeRoutes.notifications()), { returnTo: "/pages/store/notifications" }),
      )}
      hitSlop={8}
      accessibilityRole="button"
      accessibilityLabel={unread > 0 ? `MB Shop bildirimleri, ${unread} okunmamış` : "MB Shop bildirimleri"}
      style={[styles.button, { backgroundColor: colors.inputBackground, borderColor: colors.border }]}
    >
      <Ionicons name="notifications-outline" size={20} color={colors.text} />
      <Badge count={unread} testID="store-notifications-badge" />
    </Pressable>
  );
}

export function FavoritesButton() {
  const router = useRouter();
  const guard = useNavigationGuard();
  const { colors } = useTheme();
  const { favoriteIds } = useFavorites();
  const requireAuth = useRequireAuth();
  return (
    <Pressable
      testID="favorites-button"
      onPress={guard(() => requireAuth("favorites", () => router.push(storeRoutes.favorites()), { returnTo: "/pages/store/favorites" }))}
      hitSlop={8}
      accessibilityRole="button"
      accessibilityLabel={favoriteIds.length > 0 ? `Favoriler, ${favoriteIds.length} ürün` : "Favoriler"}
      style={[styles.button, { backgroundColor: colors.inputBackground, borderColor: colors.border }]}
    >
      <Ionicons name="heart-outline" size={20} color={colors.text} />
    </Pressable>
  );
}

const styles = StyleSheet.create({
  button: { width: 40, height: 40, borderRadius: 20, alignItems: "center", justifyContent: "center", borderWidth: StyleSheet.hairlineWidth },
  badge: { position: "absolute", top: -3, right: -3, minWidth: 18, height: 18, borderRadius: 9, paddingHorizontal: 4, alignItems: "center", justifyContent: "center" },
  badgeText: { color: "#FFFFFF", fontSize: 10, fontWeight: "800" },
});
