import { OrderSuccessScreen } from "../../../features/store/screens/OrderSuccessScreen";
import { AuthGate } from "../../../shared/auth/AuthGate";

function OrderSuccessRoute() {
  return <OrderSuccessScreen />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function OrderSuccessRouteGuarded() {
  return (
    <AuthGate reason="orders" icon="receipt-outline">
      <OrderSuccessRoute />
    </AuthGate>
  );
}
