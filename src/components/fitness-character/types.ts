import type { ImageSourcePropType } from "react-native";

/** Karakterin oynatabildigi animasyonlar. Yeni hareket: registry.ts'e bir kayit + bir .glb dosyasi. */
export type CharacterAnimation = "idle" | "thumbsUp" | "cheer" | "clap" | "wave" | "squat";

/** Kameranin kareye sigdirdigi alan ve karakterin donusu (metre / derece). */
export type CharacterView = {
  /** Karenin dikey merkezi (zeminden yukseklik). */
  centerY: number;
  /** Kareye sigmasi gereken yukseklik ve genislik. */
  height: number;
  width: number;
  /** Karakterin kendi ekseninde donusu: 0 = kameraya bakar. */
  yaw: number;
};

export type CharacterAnimationDefinition = {
  /** Yalnizca iskelet hareketini tasiyan .glb (model dosyasi ortaktir, tekrar yuklenmez). */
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
