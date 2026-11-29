import { NotificationSettings } from "../../../shared/notifications/NotificationSettings";
import { AuthGate } from "../../../shared/auth/AuthGate";

/** MB Shop bildirim ayarlari: siparis durumu ve MB Shop kampanyalari. */
function StoreNotificationSettingsRoute() {
  return <NotificationSettings app="mbshop" />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function StoreNotificationSettingsRouteGuarded() {
  return (
    <AuthGate reason="notifications" icon="notifications-outline">
      <StoreNotificationSettingsRoute />
    </AuthGate>
  );
}
