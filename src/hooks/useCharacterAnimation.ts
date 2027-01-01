import { useCallback, useState } from "react";

import type { CharacterAnimation } from "../components/fitness-character";

type State = { base: CharacterAnimation; once: CharacterAnimation | null; playKey: number };

/**
 * Karakterin ne yaptigini yonetir: surekli bir temel animasyon (bekleme, squat...) ve araya giren tek seferlik
 * hareketler (basparmak). Tek seferlik hareket bitince karakter kendiliginden temel animasyona doner.
 *
 * const coach = useCharacterAnimation("idle");
 * <FitnessCharacter {...coach.characterProps} />
 * coach.playOnce("thumbsUp");
 */
export function useCharacterAnimation(initial: CharacterAnimation = "idle", initialOnce: CharacterAnimation | null = null) {
  const [state, setState] = useState<State>({ base: initial, once: initialOnce, playKey: 0 });

  const setBase = useCallback((base: CharacterAnimation) => {
    setState((prev) => ({ base, once: null, playKey: prev.playKey + 1 }));
  }, []);

  const playOnce = useCallback((once: CharacterAnimation) => {
    setState((prev) => ({ ...prev, once, playKey: prev.playKey + 1 }));
  }, []);

  const onFinished = useCallback((finished: CharacterAnimation) => {
    // Gec gelen bitis olayi, bu arada baslatilan baska bir hareketi kesmemeli.
    setState((prev) => (prev.once === finished ? { ...prev, once: null } : prev));
  }, []);

  const animation = state.once ?? state.base;
  return { animation, setBase, playOnce, characterProps: { animation, playKey: state.playKey, onFinished } };
}
