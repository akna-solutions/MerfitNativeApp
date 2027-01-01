import type { CharacterView } from "../types";

/** Gecis sirasinda klip agirliklari. Toplami her zaman 1'dir; yarida kesilen gecis sicramadan yon degistirir. */
export function stepWeights(weights: Map<string, number>, current: string, deltaSec: number, fadeSec: number): void {
  const before = weights.get(current) ?? 0;
  const step = fadeSec > 0 ? deltaSec / fadeSec : 1;
  const after = Math.min(1, before + step);
  const othersBefore = 1 - before;
  const scale = othersBefore > 1e-6 ? (1 - after) / othersBefore : 0;
  for (const [name, weight] of weights) {
    if (name !== current) weights.set(name, weight * scale);
  }
  weights.set(current, after);
}

/** Verilen alan (genislik x yukseklik, metre) kareye tam sigacak sekilde kamera uzakligi. */
export function cameraDistance(view: Pick<CharacterView, "height" | "width">, aspect: number, fovDeg: number): number {
  const halfHeight = Math.max(view.height, view.width / Math.max(aspect, 0.01)) / 2;
  return halfHeight / Math.tan((fovDeg * Math.PI) / 360);
}

/**
 * Kare hizi yoneticisi: 60 fps ile baslar; cihaz yetisemiyorsa kalici olarak 30 fps'e iner ki animasyon takilmak
 * yerine esit araliklarla aksin ve pil bosuna harcanmasin.
 */
export class FrameGovernor {
  private minIntervalMs = 0;
  private lastFrame = -Infinity;
  private slowFrames = 0;
  private frames = 0;

  get isThrottled(): boolean {
    return this.minIntervalMs > 0;
  }

  /** Bu requestAnimationFrame'de cizilmeli mi? */
  shouldRender(nowMs: number): boolean {
    const elapsed = nowMs - this.lastFrame;
    // rAF zamanlari tam katlara denk gelmez; 2 ms tolerans 30 fps hedefinin 20 fps'e dusmesini onler.
    if (elapsed < this.minIntervalMs - 2) return false;
    if (!this.isThrottled && Number.isFinite(elapsed)) {
      this.frames += 1;
      if (elapsed > 24) this.slowFrames += 1;
      if (this.frames >= 90) {
        if (this.slowFrames > 45) this.minIntervalMs = 1000 / 30;
        this.frames = 0;
        this.slowFrames = 0;
      }
    }
    this.lastFrame = nowMs;
    return true;
  }
}
