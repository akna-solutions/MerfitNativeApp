import * as SplashScreen from "expo-splash-screen";
import { useCallback, useEffect, useRef, useState } from "react";
import { Animated, Easing, StyleSheet, View } from "react-native";

import { BrandWordmark } from "./BrandMark";
import { BRAND_BLACK, BRAND_BLUE, NATIVE_SPLASH_WORDMARK_WIDTH } from "./brandMark";
import { useReducedMotion } from "../motion/useReducedMotion";

/** Acilis ekraninin en az gorunme suresi; logo bir an yanip sonmesin. */
const MIN_VISIBLE_MS = 600;
/** Hazir olunmadiysa bu sureden sonra ince bir yukleniyor cizgisi belirir. */
const SHOW_PROGRESS_AFTER_MS = 2000;
/** Uygulama hic hazir olmasa bile acilis ekrani bu sureden sonra kalkar (kilitlenmeyi onler). */
const FAILSAFE_MS = 8000;

type Props = {
  /** Uygulama ilk ekrani gostermeye hazir mi (orn. kayitli oturum okundu mu). */
  ready: boolean;
  /** Cikis animasyonu bittiginde cagrilir; ust bilesen acilis ekranini kaldirir. */
  onFinish: () => void;
};

/**
 * Native acilis ekraninin birebir devami olan JS acilis ekrani: duz marka siyahi uzerinde, native ekranla
 * ayni boyutta ve ayni yerde duran "MB | FIT" yazi logosu. Slogan, rozet, desen ya da giris animasyonu
 * yoktur; gecis fark edilmez. Uygulama hazir olunca kisa bir solma ile kalkar. Bekleme uzarsa altta ince
 * bir yukleniyor cizgisi belirir.
 */
export function BrandSplash({ ready, onFinish }: Props) {
  const reducedMotion = useReducedMotion();

  const [minElapsed, setMinElapsed] = useState(false);
  const [timedOut, setTimedOut] = useState(false);
  const [showProgress, setShowProgress] = useState(false);
  const exiting = useRef(false);

  const progressOpacity = useRef(new Animated.Value(0)).current;
  const progressSlide = useRef(new Animated.Value(0)).current;
  const exit = useRef(new Animated.Value(0)).current;

  const hideNativeSplash = useCallback(() => {
    SplashScreen.hideAsync().catch(() => {
      // Native acilis ekrani zaten kapanmissa (orn. web, hizli yeniden yukleme) yok sayilir.
    });
  }, []);

  useEffect(() => {
    const timers = [
      setTimeout(() => setMinElapsed(true), reducedMotion ? 300 : MIN_VISIBLE_MS),
      setTimeout(() => setShowProgress(true), SHOW_PROGRESS_AFTER_MS),
      setTimeout(() => setTimedOut(true), FAILSAFE_MS),
    ];
    return () => timers.forEach(clearTimeout);
  }, [reducedMotion]);

  // Uzun bekleyiste ince, sonsuz kayan yukleniyor cizgisi.
  useEffect(() => {
    if (!showProgress || ready) return;
    Animated.timing(progressOpacity, { toValue: 1, duration: 300, useNativeDriver: true }).start();
    if (reducedMotion) return;
    const loop = Animated.loop(
      Animated.timing(progressSlide, {
        toValue: 1,
        duration: 1100,
        easing: Easing.inOut(Easing.cubic),
        useNativeDriver: true,
      }),
    );
    loop.start();
    return () => loop.stop();
  }, [showProgress, ready, reducedMotion, progressOpacity, progressSlide]);

  // Cikis: yalnizca solma.
  useEffect(() => {
    if (exiting.current) return;
    if (!timedOut && !(ready && minElapsed)) return;
    exiting.current = true;
    Animated.timing(exit, {
      toValue: 1,
      duration: reducedMotion ? 160 : 280,
      easing: Easing.out(Easing.cubic),
      useNativeDriver: true,
    }).start(() => onFinish());
  }, [ready, minElapsed, timedOut, reducedMotion, exit, onFinish]);

  return (
    <Animated.View
      testID="brand-splash"
      accessibilityLabel="MB Fit açılıyor"
      onLayout={hideNativeSplash}
      style={[styles.root, { opacity: exit.interpolate({ inputRange: [0, 1], outputRange: [1, 0] }) }]}
    >
      <View style={styles.markCenter} pointerEvents="none">
        <BrandWordmark width={NATIVE_SPLASH_WORDMARK_WIDTH} />
      </View>

      <Animated.View style={[styles.progressTrack, { opacity: progressOpacity }]} testID="brand-splash-progress">
        <Animated.View
          style={[
            styles.progressBar,
            {
              transform: [{ translateX: progressSlide.interpolate({ inputRange: [0, 1], outputRange: [-44, 120] }) }],
            },
          ]}
        />
      </Animated.View>
    </Animated.View>
  );
}

const styles = StyleSheet.create({
  root: { position: "absolute", top: 0, right: 0, bottom: 0, left: 0, backgroundColor: BRAND_BLACK, zIndex: 1000, elevation: 1000 },
  markCenter: { position: "absolute", top: 0, right: 0, bottom: 0, left: 0, alignItems: "center", justifyContent: "center" },
  progressTrack: {
    position: "absolute",
    bottom: 72,
    alignSelf: "center",
    width: 120,
    height: 2,
    borderRadius: 1,
    overflow: "hidden",
    backgroundColor: "rgba(255,255,255,0.08)",
  },
  progressBar: { width: 44, height: 2, borderRadius: 1, backgroundColor: BRAND_BLUE },
});
