import type { CharacterAnimationDefinition, CharacterView } from "./types";

/*
 * Egzersiz animasyonlari. Her .glb iskelet hareketini ve hareketin ekipmanini (halter, bench, kablo...) tasir.
 * Kadraj degerleri tools/character/glb3.py ciktisidir: butun tekrar boyunca vucut ve ekipman kareye sigar.
 */
function exercise(source: number, poster: number, label: string, view: CharacterView): CharacterAnimationDefinition {
  return { source, poster, loop: true, fadeIn: 0.35, view, label: `MBFit koçu ${label} hareketini gösteriyor` };
}

/** Anahtar, egzersizin katalogdaki Ingilizce adidir (kucuk harf, tireli). */
export const EXERCISE_ANIMATIONS = {
  "arnold-press": exercise(
    require("../../../assets/character/animations/arnold-press.glb"),
    require("../../../assets/character/posters/arnold-press.png"),
    "Arnold press",
    { centerX: 0.05, centerY: 0.76, height: 1.99, width: 1.17, yaw: 29, tilt: 0.11 },
  ),
  "back-squat": exercise(
    require("../../../assets/character/animations/back-squat.glb"),
    require("../../../assets/character/posters/back-squat.png"),
    "barbell squat",
    { centerX: -0.01, centerY: 0.81, height: 2.01, width: 1.49, yaw: 38, tilt: 0.06 },
  ),
  "barbell-curl": exercise(
    require("../../../assets/character/animations/barbell-curl.glb"),
    require("../../../assets/character/posters/barbell-curl.png"),
    "barbell curl",
    { centerX: 0.1, centerY: 0.81, height: 2, width: 1.28, yaw: 25, tilt: 0.06 },
  ),
  "barbell-row": exercise(
    require("../../../assets/character/animations/barbell-row.glb"),
    require("../../../assets/character/posters/barbell-row.png"),
    "barbell row",
    { centerX: 0.11, centerY: 0.58, height: 1.58, width: 1.41, yaw: 132, tilt: 0.18 },
  ),
  "bench-press": exercise(
    require("../../../assets/character/animations/bench-press.glb"),
    require("../../../assets/character/posters/bench-press.png"),
    "bench press",
    { centerX: -0.17, centerY: 0.58, height: 1.66, width: 1.72, yaw: 55, tilt: 0.34 },
  ),
  "bulgarian-split-squat": exercise(
    require("../../../assets/character/animations/bulgarian-split-squat.glb"),
    require("../../../assets/character/posters/bulgarian-split-squat.png"),
    "Bulgar split squat",
    { centerX: -0.22, centerY: 0.79, height: 1.96, width: 1.53, yaw: 61, tilt: 0.06 },
  ),
  "burpee": exercise(
    require("../../../assets/character/animations/burpee.glb"),
    require("../../../assets/character/posters/burpee.png"),
    "burpee",
    { centerX: 0.01, centerY: 1.07, height: 2.55, width: 1.71, yaw: 65, tilt: 0.11 },
  ),
  "cable-crossover": exercise(
    require("../../../assets/character/animations/cable-crossover.glb"),
    require("../../../assets/character/posters/cable-crossover.png"),
    "cable crossover",
    { centerX: -0.12, centerY: 1.04, height: 2.49, width: 2.43, yaw: 20, tilt: 0.1 },
  ),
  "calf-raise": exercise(
    require("../../../assets/character/animations/calf-raise.glb"),
    require("../../../assets/character/posters/calf-raise.png"),
    "calf raise",
    { centerX: 0, centerY: 0.89, height: 2.17, width: 1.07, yaw: 145, tilt: 0.08 },
  ),
  "crunch": exercise(
    require("../../../assets/character/animations/crunch.glb"),
    require("../../../assets/character/posters/crunch.png"),
    "mekik (crunch)",
    { centerX: -0.13, centerY: 0.21, height: 0.93, width: 2.11, yaw: 67, tilt: 0.23, floor: false },
  ),
  "deadlift": exercise(
    require("../../../assets/character/animations/deadlift.glb"),
    require("../../../assets/character/posters/deadlift.png"),
    "deadlift",
    { centerX: 0.04, centerY: 0.8, height: 2.04, width: 1.39, yaw: 47, tilt: 0.11 },
  ),
  "dips": exercise(
    require("../../../assets/character/animations/dips.glb"),
    require("../../../assets/character/posters/dips.png"),
    "dips",
    { centerX: -0.06, centerY: 1.02, height: 2.45, width: 1.18, yaw: 41, tilt: 0.12 },
  ),
  "dumbbell-curl": exercise(
    require("../../../assets/character/animations/dumbbell-curl.glb"),
    require("../../../assets/character/posters/dumbbell-curl.png"),
    "dumbbell curl",
    { centerX: 0.03, centerY: 0.81, height: 1.99, width: 1.14, yaw: 25, tilt: 0.05 },
  ),
  "dumbbell-fly": exercise(
    require("../../../assets/character/animations/dumbbell-fly.glb"),
    require("../../../assets/character/posters/dumbbell-fly.png"),
    "dumbbell fly",
    { centerX: -0.13, centerY: 0.49, height: 1.58, width: 1.58, yaw: 37, tilt: 0.38 },
  ),
  "face-pull": exercise(
    require("../../../assets/character/animations/face-pull.glb"),
    require("../../../assets/character/posters/face-pull.png"),
    "face pull",
    { centerX: 0.24, centerY: 1, height: 2.41, width: 1.55, yaw: 138, tilt: 0.15 },
  ),
  "front-raise": exercise(
    require("../../../assets/character/animations/front-raise.glb"),
    require("../../../assets/character/posters/front-raise.png"),
    "front raise",
    { centerX: 0.12, centerY: 0.8, height: 2, width: 1.32, yaw: 43, tilt: 0.09 },
  ),
  "front-squat": exercise(
    require("../../../assets/character/animations/front-squat.glb"),
    require("../../../assets/character/posters/front-squat.png"),
    "front squat",
    { centerX: -0, centerY: 0.8, height: 1.97, width: 1.48, yaw: 39, tilt: 0.04 },
  ),
  "glute-bridge": exercise(
    require("../../../assets/character/animations/glute-bridge.glb"),
    require("../../../assets/character/posters/glute-bridge.png"),
    "glute bridge",
    { centerX: -0.17, centerY: 0.17, height: 0.73, width: 2.14, yaw: 73, tilt: 0.19, floor: false },
  ),
  "hammer-curl": exercise(
    require("../../../assets/character/animations/hammer-curl.glb"),
    require("../../../assets/character/posters/hammer-curl.png"),
    "hammer curl",
    { centerX: 0, centerY: 0.81, height: 1.99, width: 1.09, yaw: 25, tilt: 0.05 },
  ),
  "hanging-leg-raise": exercise(
    require("../../../assets/character/animations/hanging-leg-raise.glb"),
    require("../../../assets/character/posters/hanging-leg-raise.png"),
    "barda bacak kaldırma",
    { centerX: 0.08, centerY: 1.11, height: 2.81, width: 1.96, yaw: 55, tilt: 0.05 },
  ),
  "hip-thrust": exercise(
    require("../../../assets/character/animations/hip-thrust.glb"),
    require("../../../assets/character/posters/hip-thrust.png"),
    "hip thrust",
    { centerX: -0.11, centerY: 0.37, height: 1.3, width: 1.5, yaw: 31, tilt: 0.39 },
  ),
  "incline-dumbbell-press": exercise(
    require("../../../assets/character/animations/incline-dumbbell-press.glb"),
    require("../../../assets/character/posters/incline-dumbbell-press.png"),
    "incline dumbbell press",
    { centerX: 0.06, centerY: 0.64, height: 1.77, width: 1.31, yaw: 51, tilt: 0.19 },
  ),
  "jump-rope": exercise(
    require("../../../assets/character/animations/jump-rope.glb"),
    require("../../../assets/character/posters/jump-rope.png"),
    "ip atlama",
    { centerX: 0.14, centerY: 0.95, height: 2.29, width: 1.37, yaw: 22, tilt: 0.04 },
  ),
  "jumping-jack": exercise(
    require("../../../assets/character/animations/jumping-jack.glb"),
    require("../../../assets/character/posters/jumping-jack.png"),
    "jumping jack",
    { centerX: -0.01, centerY: 0.97, height: 2.31, width: 1.85, yaw: 15, tilt: 0.02 },
  ),
  "kettlebell-swing": exercise(
    require("../../../assets/character/animations/kettlebell-swing.glb"),
    require("../../../assets/character/posters/kettlebell-swing.png"),
    "kettlebell swing",
    { centerX: 0.16, centerY: 0.81, height: 2.01, width: 1.4, yaw: 70, tilt: 0.09 },
  ),
  "lat-pulldown": exercise(
    require("../../../assets/character/animations/lat-pulldown.glb"),
    require("../../../assets/character/posters/lat-pulldown.png"),
    "lat pulldown",
    { centerX: 0.08, centerY: 1.08, height: 2.56, width: 1.22, yaw: 148, tilt: 0.13 },
  ),
  "lateral-raise": exercise(
    require("../../../assets/character/animations/lateral-raise.glb"),
    require("../../../assets/character/posters/lateral-raise.png"),
    "lateral raise",
    { centerX: 0, centerY: 0.81, height: 2.01, width: 1.85, yaw: 16, tilt: 0.08 },
  ),
  "leg-curl": exercise(
    require("../../../assets/character/animations/leg-curl.glb"),
    require("../../../assets/character/posters/leg-curl.png"),
    "leg curl",
    { centerX: -0.15, centerY: 0.42, height: 1.28, width: 1.71, yaw: 116, tilt: 0.28 },
  ),
  "leg-extension": exercise(
    require("../../../assets/character/animations/leg-extension.glb"),
    require("../../../assets/character/posters/leg-extension.png"),
    "leg extension",
    { centerX: 0.25, centerY: 0.63, height: 1.67, width: 1.58, yaw: 67, tilt: 0.16 },
  ),
  "leg-press": exercise(
    require("../../../assets/character/animations/leg-press.glb"),
    require("../../../assets/character/posters/leg-press.png"),
    "leg press",
    { centerX: 0.21, centerY: 0.56, height: 1.55, width: 1.94, yaw: 80, tilt: 0.2 },
  ),
  "mountain-climber": exercise(
    require("../../../assets/character/animations/mountain-climber.glb"),
    require("../../../assets/character/posters/mountain-climber.png"),
    "mountain climber",
    { centerX: -0.09, centerY: 0.25, height: 1.03, width: 2.09, yaw: 61, tilt: 0.18, floor: false },
  ),
  "overhead-triceps-extension": exercise(
    require("../../../assets/character/animations/overhead-triceps-extension.glb"),
    require("../../../assets/character/posters/overhead-triceps-extension.png"),
    "overhead triceps extension",
    { centerX: 0.06, centerY: 0.85, height: 2.11, width: 1.17, yaw: 134, tilt: 0.14 },
  ),
  "plank": exercise(
    require("../../../assets/character/animations/plank.glb"),
    require("../../../assets/character/posters/plank.png"),
    "plank",
    { centerX: -0.08, centerY: 0.09, height: 0.64, width: 2.09, yaw: 59, tilt: 0.19, floor: false },
  ),
  "pull-up": exercise(
    require("../../../assets/character/animations/pull-up.glb"),
    require("../../../assets/character/posters/pull-up.png"),
    "barfiks",
    { centerX: -0.01, centerY: 1.15, height: 2.81, width: 1.84, yaw: 153, tilt: 0.05 },
  ),
  "push-up": exercise(
    require("../../../assets/character/animations/push-up.glb"),
    require("../../../assets/character/posters/push-up.png"),
    "şınav",
    { centerX: -0.09, centerY: 0.26, height: 1.05, width: 2.09, yaw: 60, tilt: 0.18, floor: false },
  ),
  "rear-delt-fly": exercise(
    require("../../../assets/character/animations/rear-delt-fly.glb"),
    require("../../../assets/character/posters/rear-delt-fly.png"),
    "rear delt fly",
    { centerX: 0.21, centerY: 0.52, height: 1.46, width: 1.46, yaw: 145, tilt: 0.23 },
  ),
  "romanian-deadlift": exercise(
    require("../../../assets/character/animations/romanian-deadlift.glb"),
    require("../../../assets/character/posters/romanian-deadlift.png"),
    "Romanian deadlift",
    { centerX: 0.14, centerY: 0.8, height: 2.01, width: 1.34, yaw: 132, tilt: 0.15 },
  ),
  "russian-twist": exercise(
    require("../../../assets/character/animations/russian-twist.glb"),
    require("../../../assets/character/posters/russian-twist.png"),
    "Russian twist",
    { centerX: 0.07, centerY: 0.24, height: 1.28, width: 1.68, yaw: 35, tilt: 0.23, floor: false },
  ),
  "seated-cable-row": exercise(
    require("../../../assets/character/animations/seated-cable-row.glb"),
    require("../../../assets/character/posters/seated-cable-row.png"),
    "seated cable row",
    { centerX: 0.33, centerY: 0.68, height: 1.78, width: 1.71, yaw: 127, tilt: 0.2 },
  ),
  "shoulder-press": exercise(
    require("../../../assets/character/animations/shoulder-press.glb"),
    require("../../../assets/character/posters/shoulder-press.png"),
    "shoulder press",
    { centerX: 0.05, centerY: 0.76, height: 1.99, width: 1.17, yaw: 29, tilt: 0.11 },
  ),
  "single-arm-dumbbell-row": exercise(
    require("../../../assets/character/animations/single-arm-dumbbell-row.glb"),
    require("../../../assets/character/posters/single-arm-dumbbell-row.png"),
    "tek kol dumbbell row",
    { centerX: 0.03, centerY: 0.49, height: 1.4, width: 1.42, yaw: 67, tilt: 0.18 },
  ),
  "skull-crusher": exercise(
    require("../../../assets/character/animations/skull-crusher.glb"),
    require("../../../assets/character/posters/skull-crusher.png"),
    "skull crusher",
    { centerX: -0.15, centerY: 0.51, height: 1.53, width: 1.79, yaw: 50, tilt: 0.2 },
  ),
  "treadmill-running": exercise(
    require("../../../assets/character/animations/treadmill-running.glb"),
    require("../../../assets/character/posters/treadmill-running.png"),
    "koşu bandında koşu",
    { centerX: 0.11, centerY: 0.83, height: 2.18, width: 1.99, yaw: 61, tilt: 0.1, floor: false },
  ),
  "triceps-pushdown": exercise(
    require("../../../assets/character/animations/triceps-pushdown.glb"),
    require("../../../assets/character/posters/triceps-pushdown.png"),
    "triceps pushdown",
    { centerX: 0.21, centerY: 1.02, height: 2.44, width: 1.5, yaw: 112, tilt: 0.09 },
  ),
  "walking-lunge": exercise(
    require("../../../assets/character/animations/walking-lunge.glb"),
    require("../../../assets/character/posters/walking-lunge.png"),
    "walking lunge",
    { centerX: 0.14, centerY: 0.81, height: 1.99, width: 1.38, yaw: 59, tilt: 0.06 },
  ),
};

export type ExerciseAnimation = keyof typeof EXERCISE_ANIMATIONS;

/** Katalogda baska adla gecen ama hareketi ve ekipmani ayni olan egzersizler. */
const ALIASES: Record<string, ExerciseAnimation | "squat"> = {
  squat: "squat",
  "bodyweight squat": "squat",
  "barbell squat": "back-squat",
  "barbell back squat": "back-squat",
  "barbell bench press": "bench-press",
  "bent over barbell row": "barbell-row",
  "dumbbell calf raise": "calf-raise",
  "standing calf raise": "calf-raise",
  "dumbbell incline press": "incline-dumbbell-press",
  "dumbbell lateral raise": "lateral-raise",
  "dumbbell overhead triceps extension": "overhead-triceps-extension",
  "dumbbell row": "single-arm-dumbbell-row",
  "dumbbell shoulder press": "shoulder-press",
  "barbell romanian deadlift": "romanian-deadlift",
  "jumping rope": "jump-rope",
  pushup: "push-up",
  pullup: "pull-up",
  dip: "dips",
  lunge: "walking-lunge",
  "treadmill run": "treadmill-running",
};

/** Egzersiz adini animasyona cevirir; buyuk/kucuk harf, tire ve cogul eki (Push-Ups) fark etmez. */
export function findExerciseAnimation(exerciseName: string): ExerciseAnimation | "squat" | null {
  const name = exerciseName.trim().toLowerCase().replace(/[\s-]+/g, " ");
  for (const candidate of [name, name.replace(/s$/, "")]) {
    if (Object.hasOwn(ALIASES, candidate)) return ALIASES[candidate];
    const key = candidate.replace(/ /g, "-");
    if (Object.hasOwn(EXERCISE_ANIMATIONS, key)) return key as ExerciseAnimation;
  }
  return null;
}
