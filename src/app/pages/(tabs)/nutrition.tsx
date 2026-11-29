import { AuthGate } from "../../../shared/auth/AuthGate";
import { FitnessProfileGate } from "../../../shared/profile/FitnessProfileGate";
import { NutritionScreen } from "../nutrition/NutritionScreen";

/** Kisisel beslenme programi, kalori ve makro hedefleri uyelere ozeldir. */
export default function NutritionTab() {
  return (
    <AuthGate reason="nutrition" inTabs icon="restaurant-outline">
      <FitnessProfileGate>
        <NutritionScreen />
      </FitnessProfileGate>
    </AuthGate>
  );
}
