import { LeaderboardScreen } from "./LeaderboardScreen";
import { AuthGate } from "../../../shared/auth/AuthGate";

function LeaderboardRoute() {
  return <LeaderboardScreen />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function LeaderboardRouteGuarded() {
  return (
    <AuthGate reason="leaderboard" icon="trophy-outline">
      <LeaderboardRoute />
    </AuthGate>
  );
}
