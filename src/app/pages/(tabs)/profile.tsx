import { AuthGate } from "../../../shared/auth/AuthGate";
import { ProfileScreen } from "../profile/ProfileScreen";

export default function ProfileTab() {
  return (
    <AuthGate reason="profile" inTabs icon="person-outline">
      <ProfileScreen />
    </AuthGate>
  );
}
