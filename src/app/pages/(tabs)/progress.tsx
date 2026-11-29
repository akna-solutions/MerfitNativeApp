import { AuthGate } from "../../../shared/auth/AuthGate";
import { FitnessProfileGate } from "../../../shared/profile/FitnessProfileGate";
import { ProgressScreen } from "../progress/ProgressScreen";

/** Kisisel gelisim ve ilerleme takibi uyelere ozeldir. */
export default function ProgressTab() {
  return (
    <AuthGate reason="progress" inTabs icon="stats-chart-outline">
      <FitnessProfileGate>
        <ProgressScreen />
      </FitnessProfileGate>
    </AuthGate>
  );
}
