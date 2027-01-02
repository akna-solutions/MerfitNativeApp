import type { ImageSourcePropType } from "react-native";

import type { ExerciseAnimation } from "./exercises";

/** Karakterin oynatabildigi animasyonlar. Yeni hareket: registry.ts'e bir kayit + bir .glb dosyasi. */
export type CharacterAnimation = "idle" | "thumbsUp" | "cheer" | "clap" | "wave" | "squat" | ExerciseAnimation;

/** Kameranin kareye sigdirdigi alan ve karakterin donusu (metre / derece). */
export type CharacterView = {
  /** Karenin dikey merkezi (zeminden yukseklik). */
  centerY: number;
  /** Kareye sigmasi gereken yukseklik ve genislik. */
  height: number;
  width: number;
  /** Karakterin kendi ekseninde donusu: 0 = kameraya bakar. */
  yaw: number;
  /** Karenin yatay merkezi; ekipman karakterin bir yaninda kaldiginda kullanilir. */
  centerX?: number;
  /** Kameranin yukaridan bakisi (yukseklik / uzaklik). */
  tilt?: number;
  /** false: zemin halkasi gizlenir (mat veya kosu bandi uzerindeki hareketler). */
  floor?: boolean;
};

export type CharacterAnimationDefinition = {
  /** Iskelet hareketini ve varsa ekipmani tasiyan .glb (karakter modeli dosyasi ortaktir, tekrar yuklenmez). */
  source: number;
  /** 3D yuklenene kadar ve 3D desteklenmediginde gosterilen ayni pozdaki gorsel. */
  poster: ImageSourcePropType;
  loop: boolean;
  /** Bu animasyona gecis suresi (sn). */
  fadeIn: number;
  view: CharacterView;
  /** Ekran okuyucu metni. */
  label: string;
};
