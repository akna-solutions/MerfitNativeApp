import { Component, lazy, Suspense, useState, type ReactNode } from "react";
import { Image, StyleSheet, View, type StyleProp, type ViewStyle } from "react-native";

import { useReducedMotion } from "../../shared/motion/useReducedMotion";
import { CHARACTER_ANIMATIONS, CHARACTER_BACKGROUND } from "./registry";
import { supportsCharacter3D } from "./support";
import type { CharacterAnimation } from "./types";

// three ve 3D motor yalnizca karakter ilk kez gosterilecegi zaman yuklenir; acilis suresini etkilemez.
const CharacterCanvas = lazy(() => import("./CharacterCanvas"));

const ACCENT = "#2563EB";

export type FitnessCharacterProps = {
  animation: CharacterAnimation;
  /** Degistirilince ayni animasyon bastan oynar (bkz. useCharacterAnimation). */
  playKey?: number;
  paused?: boolean;
  style?: StyleProp<ViewStyle>;
  accessibilityLabel?: string;
  onLoop?: (animation: CharacterAnimation) => void;
  onFinished?: (animation: CharacterAnimation) => void;
};

/**
 * MBFit karakteri. Kapladigi alani style belirler. 3D hazir olana kadar ayni pozdaki gorsel durur; 3D
 * desteklenmiyorsa, yuklenemezse veya "Hareketi azalt" aciksa gorsel kalici olur.
 */
export function FitnessCharacter({
  animation,
  playKey = 0,
  paused = false,
  style,
  accessibilityLabel,
  onLoop,
  onFinished,
}: FitnessCharacterProps) {
  const reducedMotion = useReducedMotion();
  const [supported] = useState(supportsCharacter3D);
  const [failed, setFailed] = useState(false);
  const [ready, setReady] = useState(false);
  const show3D = supported && !failed && !reducedMotion;

  function handleError(error: unknown) {
    if (__DEV__) console.warn("[Karakter] 3D gösterilemedi:", error);
    setFailed(true);
  }

  return (
    <View
      accessible
      accessibilityRole="image"
      accessibilityLabel={accessibilityLabel ?? CHARACTER_ANIMATIONS[animation].label}
      style={[styles.container, styles.studio, style]}
    >
      {show3D ? (
        <CanvasBoundary onError={handleError}>
          <Suspense fallback={null}>
            <CharacterCanvas
              animation={animation}
              playKey={playKey}
              paused={paused}
              background={CHARACTER_BACKGROUND}
              accent={ACCENT}
              onReady={() => setReady(true)}
              onError={handleError}
              onLoop={onLoop}
              onFinished={onFinished}
            />
          </Suspense>
        </CanvasBoundary>
      ) : null}
      {show3D && ready ? null : (
        <View style={[StyleSheet.absoluteFill, styles.studio]} testID="character-poster">
          <Image source={CHARACTER_ANIMATIONS[animation].poster} style={styles.poster} resizeMode="contain" />
        </View>
      )}
    </View>
  );
}

class CanvasBoundary extends Component<{ children: ReactNode; onError: (error: unknown) => void }, { failed: boolean }> {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch(error: unknown) {
    this.props.onError(error);
  }

  render() {
    return this.state.failed ? null : this.props.children;
  }
}

const styles = StyleSheet.create({
  container: { overflow: "hidden" },
  studio: { backgroundColor: CHARACTER_BACKGROUND },
  poster: { width: "100%", height: "100%" },
});
