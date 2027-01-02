import { GLView, type ExpoWebGLRenderingContext } from "expo-gl";
import { useEffect, useRef } from "react";
import { AppState, StyleSheet } from "react-native";

import { FrameGovernor } from "./engine/blending";
import { CharacterScene, type CharacterGL } from "./engine/CharacterScene";
import type { CharacterAnimation } from "./types";

export type CharacterCanvasProps = {
  animation: CharacterAnimation;
  /** Degisince ayni animasyon bastan oynar. */
  playKey: number;
  paused: boolean;
  background: string;
  accent: string;
  onReady: () => void;
  onError: (error: unknown) => void;
  onLoop?: (animation: CharacterAnimation) => void;
  onFinished?: (animation: CharacterAnimation) => void;
};

/**
 * 3D cizim yuzeyi. Kareler React state'ine dokunmadan cizilir; ekran yalnizca animasyon degisince render olur.
 * Uygulama arka plandayken veya paused iken cizim dongusu tamamen durur.
 */
export default function CharacterCanvas(props: CharacterCanvasProps) {
  const { animation, playKey, paused, background, accent } = props;
  const latest = useRef(props);
  const sceneRef = useRef<CharacterScene | null>(null);
  const loaded = useRef(false);
  const unmounted = useRef(false);
  const loopRef = useRef<{ start: () => void; stop: () => void } | null>(null);

  useEffect(() => {
    latest.current = props;
  });

  useEffect(() => {
    if (!loaded.current) return;
    sceneRef.current?.play(animation).catch((error) => latest.current.onError(error));
  }, [animation, playKey]);

  useEffect(() => {
    if (paused) loopRef.current?.stop();
    else if (AppState.currentState !== "background") loopRef.current?.start();
  }, [paused]);

  useEffect(() => {
    unmounted.current = false;
    const subscription = AppState.addEventListener("change", (state) => {
      if (state === "active" && !latest.current.paused) loopRef.current?.start();
      else if (state === "background") loopRef.current?.stop();
    });
    return () => {
      unmounted.current = true;
      subscription.remove();
      loopRef.current?.stop();
      sceneRef.current?.dispose();
      sceneRef.current = null;
      loaded.current = false;
    };
  }, []);

  async function handleContext(gl: ExpoWebGLRenderingContext) {
    if (unmounted.current) return;
    try {
      const scene = new CharacterScene(gl as unknown as CharacterGL, background, accent, {
        onLoop: (name) => latest.current.onLoop?.(name),
        onFinished: (name) => latest.current.onFinished?.(name),
      });
      sceneRef.current = scene;
      await scene.load();
      // Yukleme surerken istenen animasyon degismis olabilir.
      let wanted: CharacterAnimation;
      do {
        wanted = latest.current.animation;
        await scene.play(wanted);
      } while (wanted !== latest.current.animation);
      if (unmounted.current) return;
      loaded.current = true;
      scene.render(0);
      loopRef.current = createLoop(
        (delta) => scene.render(delta),
        (error) => latest.current.onError(error),
      );
      latest.current.onReady();
      if (!latest.current.paused && AppState.currentState !== "background") loopRef.current.start();
    } catch (error) {
      if (!unmounted.current) latest.current.onError(error);
    }
  }

  return <GLView style={StyleSheet.absoluteFill} msaaSamples={4} onContextCreate={handleContext} />;
}

function createLoop(draw: (deltaSec: number) => void, onError: (error: unknown) => void) {
  const governor = new FrameGovernor();
  let handle: number | null = null;
  let last: number | null = null;
  const tick = (now: number) => {
    handle = requestAnimationFrame(tick);
    if (!governor.shouldRender(now)) return;
    const delta = last === null ? 0 : (now - last) / 1000;
    last = now;
    try {
      draw(delta);
    } catch (error) {
      stop();
      onError(error);
    }
  };
  const stop = () => {
    if (handle !== null) cancelAnimationFrame(handle);
    handle = null;
    last = null;
  };
  return {
    start: () => {
      if (handle === null) handle = requestAnimationFrame(tick);
    },
    stop,
  };
}
