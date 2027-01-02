import { requireOptionalNativeModule } from "expo";
import { Platform } from "react-native";

/**
 * 3D cizim bu kurulumda var mi? expo-gl native bir moduldur: Expo Go'da hazir gelir, ama paket eklenmeden once
 * alinmis bir development/store build'inde yoktur. O durumda karakter gorsel olarak gosterilir, uygulama cokmez.
 */
export function supportsCharacter3D(): boolean {
  if (Platform.OS === "web") {
    return typeof window !== "undefined" && "WebGL2RenderingContext" in window;
  }
  return requireOptionalNativeModule("ExpoGL") != null;
}
