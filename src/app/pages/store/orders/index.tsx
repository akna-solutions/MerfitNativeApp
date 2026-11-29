import { OrdersScreen } from "../../../../features/store/screens/OrdersScreen";
import { AuthGate } from "../../../../shared/auth/AuthGate";

function OrdersRoute() {
  return <OrdersScreen />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function OrdersRouteGuarded() {
  return (
    <AuthGate reason="orders" icon="receipt-outline">
      <OrdersRoute />
    </AuthGate>
  );
}
