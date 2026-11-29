import { useLocalSearchParams } from "expo-router";

import { ActiveWorkout } from "../ActiveWorkout";
import { AuthGate } from "../../../../shared/auth/AuthGate";

function ActiveWorkoutRoute() {
  const { id, title, workoutPlanDayId } = useLocalSearchParams<{
    id: string;
    title?: string;
    workoutPlanDayId?: string;
  }>();

  return (
    <ActiveWorkout workoutId={id} workoutTitle={title} workoutPlanDayId={workoutPlanDayId} />
  );
}

/** Uyelere ozel ekran: misafirde nedenini anlatan giris/kayit secenegi gosterilir (bkz. shared/auth/access.ts). */
export default function ActiveWorkoutRouteGuarded() {
  return (
    <AuthGate reason="startWorkout" icon="barbell-outline">
      <ActiveWorkoutRoute />
    </AuthGate>
  );
}
