import { act, renderHook } from "@testing-library/react-native";

import { useCharacterAnimation } from "../useCharacterAnimation";

describe("useCharacterAnimation", () => {
  it("tek seferlik hareket bitince temel animasyona doner", async () => {
    const { result } = await renderHook(() => useCharacterAnimation("squat"));
    await act(async () => result.current.playOnce("thumbsUp"));
    expect(result.current.animation).toBe("thumbsUp");
    await act(async () => result.current.characterProps.onFinished("thumbsUp"));
    expect(result.current.animation).toBe("squat");
  });

  it("ayni hareket tekrar istenince bastan oynatir", async () => {
    const { result } = await renderHook(() => useCharacterAnimation());
    await act(async () => result.current.playOnce("thumbsUp"));
    const first = result.current.characterProps.playKey;
    await act(async () => result.current.playOnce("thumbsUp"));
    expect(result.current.characterProps.playKey).not.toBe(first);
  });

  it("gec gelen bitis olayi baska bir hareketi kesmez", async () => {
    const { result } = await renderHook(() => useCharacterAnimation());
    await act(async () => result.current.setBase("squat"));
    await act(async () => result.current.characterProps.onFinished("thumbsUp"));
    expect(result.current.animation).toBe("squat");
  });
});
