import { NotificationInbox } from "../../../shared/notifications/NotificationInbox";
import { AuthGate } from "../../../shared/auth/AuthGate";

/** MB FIT bildirim kutusu. MB Shop bildirimleri burada degil, /pages/store/notifications'ta listelenir. */
function NotificationsScreen() {
  return <NotificationInbox app="mbfit" />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function NotificationsScreenGuarded() {
  return (
    <AuthGate reason="notifications" icon="notifications-outline">
      <NotificationsScreen />
    </AuthGate>
  );
}
