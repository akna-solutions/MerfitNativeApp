import { WriteReviewScreen } from "../../../../features/store/screens/WriteReviewScreen";
import { AuthGate } from "../../../../shared/auth/AuthGate";

function WriteReviewRoute() {
  return <WriteReviewScreen />;
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function WriteReviewRouteGuarded() {
  return (
    <AuthGate reason="review" icon="chatbubble-ellipses-outline">
      <WriteReviewRoute />
    </AuthGate>
  );
}
