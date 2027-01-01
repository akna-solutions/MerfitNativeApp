import { cameraDistance, FrameGovernor, stepWeights } from "../engine/blending";

const total = (weights: Map<string, number>) => [...weights.values()].reduce((sum, value) => sum + value, 0);

describe("stepWeights", () => {
  it("ilk animasyonu gecissiz baslatir", () => {
    const weights = new Map<string, number>();
    stepWeights(weights, "idle", 0, 0);
    expect(weights.get("idle")).toBe(1);
  });

  it("gecis boyunca toplam agirligi 1'de tutar ve sonunda eskisini sifirlar", () => {
    const weights = new Map([["idle", 1]]);
    for (let i = 0; i < 4; i += 1) {
      stepWeights(weights, "squat", 0.05, 0.35);
      expect(total(weights)).toBeCloseTo(1);
    }
    expect(weights.get("squat")).toBeGreaterThan(0.5);
    for (let i = 0; i < 5; i += 1) stepWeights(weights, "squat", 0.05, 0.35);
    expect(weights.get("squat")).toBe(1);
    expect(weights.get("idle")).toBe(0);
  });

  it("yarida kesilen gecis kaldigi agirliktan devam eder", () => {
    const weights = new Map([["idle", 1]]);
    stepWeights(weights, "squat", 0.1, 0.4);
    stepWeights(weights, "idle", 0.01, 0.4);
    expect(weights.get("idle")).toBeCloseTo(0.775);
    stepWeights(weights, "thumbsUp", 0.1, 0.4);
    expect(total(weights)).toBeCloseTo(1);
  });
});

describe("cameraDistance", () => {
  it("genis karede yuksekligi, dar karede genisligi sigdirir", () => {
    const view = { height: 2, width: 1 };
    const wide = cameraDistance(view, 1.4, 24);
    expect(cameraDistance(view, 3, 24)).toBe(wide);
    expect(cameraDistance(view, 0.25, 24)).toBeCloseTo(wide * 2);
  });
});

describe("FrameGovernor", () => {
  function run(governor: FrameGovernor, frames: number, frameMs: number, start = 0) {
    let drawn = 0;
    for (let i = 0; i < frames; i += 1) if (governor.shouldRender(start + i * frameMs)) drawn += 1;
    return drawn;
  }

  it("cihaz yetisiyorsa her kareyi cizer", () => {
    const governor = new FrameGovernor();
    expect(run(governor, 200, 16.7)).toBe(200);
    expect(governor.isThrottled).toBe(false);
  });

  it("yavas cihazda 30 fps'e iner", () => {
    const governor = new FrameGovernor();
    run(governor, 120, 30);
    expect(governor.isThrottled).toBe(true);
    expect(run(governor, 120, 16.7, 10000)).toBe(60);
  });
});
