import { FavoritesScreen } from "../../../features/store/screens/FavoritesScreen";
import { AuthGate } from "../../../shared/auth/AuthGate";

function FavoritesRoute() {
  return <FavoritesScreen />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function FavoritesRouteGuarded() {
  return (
    <AuthGate reason="favorites" icon="heart-outline">
      <FavoritesRoute />
    </AuthGate>
  );
}
