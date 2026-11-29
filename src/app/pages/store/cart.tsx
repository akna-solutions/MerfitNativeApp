import { CartScreen } from "../../../features/store/screens/CartScreen";
import { AuthGate } from "../../../shared/auth/AuthGate";

function CartRoute() {
  return <CartScreen />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function CartRouteGuarded() {
  return (
    <AuthGate reason="cart" icon="cart-outline">
      <CartRoute />
    </AuthGate>
  );
}
