import { NotificationInbox } from "../../../shared/notifications/NotificationInbox";
import { AuthGate } from "../../../shared/auth/AuthGate";

/** MB Shop bildirim kutusu: siparis durumu ve MB Shop kampanyalari (MB FIT bildirimlerinden ayri). */
function StoreNotificationsRoute() {
  return <NotificationInbox app="mbshop" />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function StoreNotificationsRouteGuarded() {
  return (
    <AuthGate reason="notifications" icon="notifications-outline">
      <StoreNotificationsRoute />
    </AuthGate>
  );
}
