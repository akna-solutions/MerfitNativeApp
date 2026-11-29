import { AddressesScreen } from "../../../features/store/screens/AddressesScreen";
import { AuthGate } from "../../../shared/auth/AuthGate";

function AddressesRoute() {
  return <AddressesScreen />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function AddressesRouteGuarded() {
  return (
    <AuthGate reason="addresses" icon="location-outline">
      <AddressesRoute />
    </AuthGate>
  );
}
