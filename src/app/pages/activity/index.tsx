import { ActivityScreen } from "./ActivityScreen";
import { AuthGate } from "../../../shared/auth/AuthGate";

function ActivityRoute() {
  return <ActivityScreen />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function ActivityRouteGuarded() {
  return (
    <AuthGate reason="progress" icon="walk-outline">
      <ActivityRoute />
    </AuthGate>
  );
}
