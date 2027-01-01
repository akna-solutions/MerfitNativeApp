import type { CharacterAnimation, CharacterAnimationDefinition, CharacterView } from "./types";

/** Tum animasyonlarin ortak modeli: tek yuz, tek vucut, tek kiyafet. */
export const CHARACTER_MODEL: number = require("../../../assets/character/models/mbfit-character.glb");

/** Karakterin arkasindaki acik stüdyo zemini. Kiyafeti siyah oldugu icin koyu temada da acik kalir. */
export const CHARACTER_BACKGROUND = "#F3F6FC";

const FULL_BODY: CharacterView = { centerY: 0.85, height: 2.1, width: 1.0, yaw: 0 };

export const CHARACTER_ANIMATIONS: Record<CharacterAnimation, CharacterAnimationDefinition> = {
  idle: {
    source: require("../../../assets/character/animations/idle.glb"),
    poster: require("../../../assets/character/posters/idle.png"),
    loop: true,
    fadeIn: 0.35,
    view: FULL_BODY,
    label: "MBFit koçu bekliyor",
  },
  thumbsUp: {
    source: require("../../../assets/character/animations/thumbs-up.glb"),
    poster: require("../../../assets/character/posters/thumbs-up.png"),
    loop: false,
    fadeIn: 0.25,
    view: { centerY: 1.24, height: 1.24, width: 0.95, yaw: 0 },
    label: "MBFit koçu başparmağını kaldırıp seni tebrik ediyor",
  },
  squat: {
    source: require("../../../assets/character/animations/squat.glb"),
    poster: require("../../../assets/character/posters/squat.png"),
    loop: true,
    fadeIn: 0.35,
    view: { ...FULL_BODY, width: 1.25, yaw: 38 },
    label: "MBFit koçu squat hareketini gösteriyor",
  },
};

/**
 * Egzersiz adi -> karakter animasyonu. Yalnizca formu birebir uyan hareketler eslenir; benzer ama farkli
 * hareketler (Front Squat, Bulgarian Split Squat...) kendi animasyonlari gelene kadar mevcut gorselle kalir.
 */
const EXERCISE_ANIMATIONS: Record<string, CharacterAnimation> = {
  squat: "squat",
  "back squat": "squat",
  "bodyweight squat": "squat",
};

export function characterAnimationForExercise(exerciseName: string | null | undefined): CharacterAnimation | null {
  if (!exerciseName) return null;
  return EXERCISE_ANIMATIONS[exerciseName.trim().toLowerCase().replace(/[\s-]+/g, " ")] ?? null;
}
