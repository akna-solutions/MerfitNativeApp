import { OrderDetailScreen } from "../../../../features/store/screens/OrderDetailScreen";
import { AuthGate } from "../../../../shared/auth/AuthGate";

function OrderDetailRoute() {
  return <OrderDetailScreen />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function OrderDetailRouteGuarded() {
  return (
    <AuthGate reason="orders" icon="receipt-outline">
      <OrderDetailRoute />
    </AuthGate>
  );
}
