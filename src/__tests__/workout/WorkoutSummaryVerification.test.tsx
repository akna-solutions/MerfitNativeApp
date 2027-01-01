import { render, screen } from "@testing-library/react-native";

import { WorkoutSummary } from "../../app/pages/workout/WorkoutSummary";
import { mockThemeValue } from "../../test/mockTheme";

jest.mock("../../shared/theme/ThemeContext", () => ({ useTheme: () => mockThemeValue }));
// eslint-disable-next-line @typescript-eslint/no-require-imports -- jest.mock fabrikasi import kullanamaz
jest.mock("react-native-safe-area-context", () => require("react-native-safe-area-context/jest/mock").default);
jest.mock("../../app/pages/workout/components/WorkoutFeedbackCard", () => ({ WorkoutFeedbackCard: () => null }));

const baseProps = {
  title: "Full Body",
  durationLabel: "00:40",
  exercises: [],
  progress: {},
  personalRecords: [],
  saveStatus: "saved" as const,
  onDone: jest.fn(),
};

describe("WorkoutSummary - sunucu dogrulamasi", () => {
  it("dogrulanmayan antrenmanda puana sayilmadi uyarisini ve nedenleri gosterir", async () => {
    await render(
      <WorkoutSummary
        {...baseProps}
        unverifiedReasons={["Antrenman 5 dakikadan kısa sürdü.", "Setler birkaç saniye arayla girildi."]}
      />,
    );

    expect(screen.getByTestId("workout-unverified-notice")).toBeTruthy();
    expect(screen.getByText("Bu antrenman puana sayılmadı")).toBeTruthy();
    expect(screen.getByText("• Setler birkaç saniye arayla girildi.")).toBeTruthy();
  });

  it("dogrulanan antrenmanda uyari gostermez", async () => {
    await render(<WorkoutSummary {...baseProps} unverifiedReasons={null} />);

    expect(screen.queryByTestId("workout-unverified-notice")).toBeNull();
  });
});
