import { NotificationSettings } from "../../../shared/notifications/NotificationSettings";
import { AuthGate } from "../../../shared/auth/AuthGate";

/** MB FIT bildirim ayarlari (MB Shop ayarlari /pages/store/notification-settings'te). */
function NotificationsRoute() {
  return <NotificationSettings app="mbfit" />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function NotificationsRouteGuarded() {
  return (
    <AuthGate reason="notifications" icon="notifications-outline">
      <NotificationsRoute />
    </AuthGate>
  );
}
