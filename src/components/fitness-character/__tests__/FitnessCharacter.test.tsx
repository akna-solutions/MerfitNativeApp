import { render, screen } from "@testing-library/react-native";

import { characterAnimationForExercise, FitnessCharacter } from "..";
import { ExerciseVideo } from "../../../app/pages/workout/components/ExerciseVideo";
import { CHARACTER_ANIMATIONS } from "../registry";

jest.mock("../../../shared/theme/ThemeContext", () => ({
  useTheme: () => ({ colors: { card: "#FFFFFF", border: "#E5E7EB" } }),
}));

describe("FitnessCharacter", () => {
  it("3D modulu olmayan kurulumda ayni pozdaki gorseli gosterir", async () => {
    await render(<FitnessCharacter animation="squat" />);
    expect(screen.getByLabelText("MBFit koçu squat hareketini gösteriyor")).toBeTruthy();
    expect(screen.getByTestId("character-poster", { includeHiddenElements: true })).toBeTruthy();
  });
});

// Canli katalogdaki antrenmanlarda gecen egzersizler (2027-01-02).
const CATALOGUE = [
  "Arnold Press", "Back Squat", "Barbell Curl", "Barbell Row", "Bench Press", "Bulgarian Split Squat", "Burpee",
  "Cable Crossover", "Calf Raise", "Crunch", "Deadlift", "Glute Bridge", "Hanging Leg Raise",
  "Incline Dumbbell Press", "Jump Rope", "Jumping Jack", "Kettlebell Swing", "Lat Pulldown", "Lateral Raise",
  "Leg Curl", "Leg Extension", "Leg Press", "Mountain Climber", "Overhead Triceps Extension", "Plank", "Pull-Up",
  "Push-Up", "Romanian Deadlift", "Russian Twist", "Seated Cable Row", "Shoulder Press", "Single-Arm Dumbbell Row",
  "Skull Crusher", "Treadmill Running", "Triceps Pushdown",
];

describe("characterAnimationForExercise", () => {
  it.each(CATALOGUE)("katalogdaki %s hareketinin animasyonu var", (name) => {
    const animation = characterAnimationForExercise(name);
    expect(animation).not.toBeNull();
    expect(CHARACTER_ANIMATIONS[animation!].loop).toBe(true);
  });

  it("yazim farklarini ve cogul ekini tanir", () => {
    expect(characterAnimationForExercise(" back-squat ")).toBe("back-squat");
    expect(characterAnimationForExercise("Push Ups")).toBe("push-up");
    expect(characterAnimationForExercise("Dips")).toBe("dips");
    expect(characterAnimationForExercise("Bodyweight Squat")).toBe("squat");
  });

  it("karsiligi olmayan hareketi benzer bir harekete eslemez", () => {
    expect(characterAnimationForExercise("Goblet Squat")).toBeNull();
    expect(characterAnimationForExercise("constructor")).toBeNull();
    expect(characterAnimationForExercise(undefined)).toBeNull();
  });
});

describe("ExerciseVideo", () => {
  it("video yoksa hareketin animasyonunu gosterir", async () => {
    await render(<ExerciseVideo video={null} imageUrl="" exerciseName="Lat Pulldown" />);
    expect(screen.getByLabelText("MBFit koçu lat pulldown hareketini gösteriyor")).toBeTruthy();
  });

  it("animasyon ve gorsel yoksa bos kutu birakmaz", async () => {
    await render(<ExerciseVideo video={null} imageUrl="" exerciseName="Bilinmeyen Hareket" />);
    expect(screen.getByLabelText("MBFit koçu bekliyor")).toBeTruthy();
    expect(screen.getByText("Bu hareketin gösterimi yakında")).toBeTruthy();
  });
});
