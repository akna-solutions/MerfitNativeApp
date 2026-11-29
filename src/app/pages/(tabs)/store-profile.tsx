import { AuthGate } from "../../../shared/auth/AuthGate";
import { ProfileScreen } from "../profile/ProfileScreen";

/**
 * MB Shop tarafindaki profil: Store ana sayfasinin sag ustundeki profil butonundan acilir. Ayni profil ekrani, ama MB
 * Shop tarafindan (Store navbar'i ile) cikmadan. Misafirde giris/kayit secenegi gosterilir.
 */
export default function StoreProfileTab() {
  return (
    <AuthGate reason="profile" inTabs icon="person-outline">
      <ProfileScreen />
    </AuthGate>
  );
}
