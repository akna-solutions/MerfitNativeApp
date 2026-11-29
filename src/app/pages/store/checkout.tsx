import { CheckoutScreen } from "../../../features/store/screens/CheckoutScreen";
import { AuthGate } from "../../../shared/auth/AuthGate";

function CheckoutRoute() {
  return <CheckoutScreen />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function CheckoutRouteGuarded() {
  return (
    <AuthGate reason="order" icon="card-outline">
      <CheckoutRoute />
    </AuthGate>
  );
}
