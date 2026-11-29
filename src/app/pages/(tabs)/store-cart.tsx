import { AuthGate } from "../../../shared/auth/AuthGate";
import { CartScreen } from "../../../features/store/screens/CartScreen";

/** Store navbar'indaki "Sepetim" sekmesi (geri, Store ana sayfasina doner). Sepet uyelere ozeldir. */
export default function StoreCartTab() {
  return (
    <AuthGate reason="cart" inTabs icon="cart-outline">
      <CartScreen inTabs />
    </AuthGate>
  );
}
