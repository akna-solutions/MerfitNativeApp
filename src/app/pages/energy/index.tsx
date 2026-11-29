import { EnergyBalanceScreen } from "./EnergyBalanceScreen";
import { AuthGate } from "../../../shared/auth/AuthGate";

function EnergyBalanceRoute() {
  return <EnergyBalanceScreen />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function EnergyBalanceRouteGuarded() {
  return (
    <AuthGate reason="nutrition" icon="flame-outline">
      <EnergyBalanceRoute />
    </AuthGate>
  );
}
