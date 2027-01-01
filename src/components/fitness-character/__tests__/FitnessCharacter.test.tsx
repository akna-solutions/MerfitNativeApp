import { render, screen } from "@testing-library/react-native";

import { characterAnimationForExercise, FitnessCharacter } from "..";

describe("FitnessCharacter", () => {
  it("3D modulu olmayan kurulumda ayni pozdaki gorseli gosterir", async () => {
    await render(<FitnessCharacter animation="squat" />);
    expect(screen.getByLabelText("MBFit koçu squat hareketini gösteriyor")).toBeTruthy();
    expect(screen.getByTestId("character-poster", { includeHiddenElements: true })).toBeTruthy();
  });
});

describe("characterAnimationForExercise", () => {
  it("yalnizca formu birebir uyan egzersizleri esler", () => {
    expect(characterAnimationForExercise("Back Squat")).toBe("squat");
    expect(characterAnimationForExercise(" back-squat ")).toBe("squat");
    expect(characterAnimationForExercise("Front Squat")).toBeNull();
    expect(characterAnimationForExercise("Bulgarian Split Squat")).toBeNull();
    expect(characterAnimationForExercise(undefined)).toBeNull();
  });
});
