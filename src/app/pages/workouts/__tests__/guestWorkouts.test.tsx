import { act, fireEvent, render, screen, waitFor } from "@testing-library/react-native";

import { mockThemeValue } from "../../../../test/mockTheme";
import WorkoutPreviewRoute from "../../workout/preview/[id]";
import { WorkoutsScreen } from "../WorkoutsScreen";

const mockRouter = { push: jest.fn(), replace: jest.fn(), back: jest.fn(), navigate: jest.fn(), canGoBack: jest.fn(() => true) };
let mockParams: Record<string, string> = {};
const mockAuth: { status: "loading" | "signedIn" | "signedOut" } = { status: "signedOut" };
const mockGetWorkouts = jest.fn();
const mockGetWorkoutDetail = jest.fn();

jest.mock("expo-router", () => {
  const React = jest.requireActual("react");
  return {
    useRouter: () => mockRouter,
    useLocalSearchParams: () => mockParams,
    usePathname: () => "/pages/workouts",
    useFocusEffect: (cb: () => void | (() => void)) => React.useEffect(cb, [cb]),
  };
});
jest.mock("../../../../services/api/workouts", () => ({
  getWorkouts: (query: unknown) => mockGetWorkouts(query),
  getWorkoutDetail: (id: number) => mockGetWorkoutDetail(id),
}));
jest.mock("../../../../shared/auth/AuthContext", () => ({ useAuth: () => mockAuth }));
jest.mock("../../../../shared/theme/ThemeContext", () => ({ useTheme: () => mockThemeValue }));
jest.mock("@expo/vector-icons", () => ({ Ionicons: Object.assign(() => null, { glyphMap: {} }) }));
jest.mock("react-native-safe-area-context", () => require("react-native-safe-area-context/jest/mock").default);
jest.mock("expo-linear-gradient", () => ({ LinearGradient: () => null }));
jest.mock("expo-image", () => {
  const { View } = jest.requireActual("react-native");
  return { Image: (props: object) => <View {...props} /> };
});

const item = (id: number, title: string, featured = false) => ({
  id,
  title,
  tagline: null,
  durationMin: 30,
  difficulty: "Beginner",
  category: "Güç",
  muscleGroup: "Tüm Vücut",
  equipment: [],
  imageUrl: null,
  featured,
});

beforeEach(() => {
  jest.clearAllMocks();
  mockAuth.status = "signedOut";
  mockParams = {};
  mockGetWorkouts.mockResolvedValue({ items: [item(1, "Tam Vücut", true), item(2, "Core")], page: 1, pageSize: 100, totalCount: 2 });
});

describe("Misafir: antrenman katalogu", () => {
  it("listeyi gorur; kisisel oneri istenmez ve login'e yonlendirilmez", async () => {
    await render(<WorkoutsScreen />);
    expect(await screen.findAllByText("Core")).toBeTruthy();
    expect(mockGetWorkouts).toHaveBeenCalledTimes(1);
    expect(mockGetWorkouts).not.toHaveBeenCalledWith(expect.objectContaining({ personalized: true }));
    expect(mockRouter.replace).not.toHaveBeenCalled();
  });

  it("antrenmana dokununca salt okunur detaya gider (aktif antrenman baslamaz)", async () => {
    await render(<WorkoutsScreen />);
    const cards = await screen.findAllByText("Core");
    await act(async () => fireEvent.press(cards[cards.length - 1]));
    expect(mockRouter.push).toHaveBeenCalledWith({
      pathname: "/pages/workout/preview/[id]",
      params: { id: "2", title: "Core" },
    });
  });

  it("Antrenman Programım kisisel programdir; giris ister", async () => {
    await render(<WorkoutsScreen />);
    await act(async () => fireEvent.press(await screen.findByText("Antrenman Programım")));
    expect(mockRouter.push).toHaveBeenCalledWith({
      pathname: "/pages/login",
      params: { reason: "workoutPlan", returnTo: "/pages/workout/plan" },
    });
  });

  it("uye kullanicida mevcut davranis korunur: kisisel oneriler istenir, kart aktif antrenmani acar", async () => {
    mockAuth.status = "signedIn";
    await render(<WorkoutsScreen />);
    await waitFor(() => expect(mockGetWorkouts).toHaveBeenCalledWith(expect.objectContaining({ personalized: true })));
    const cards = await screen.findAllByText("Core");
    await act(async () => fireEvent.press(cards[cards.length - 1]));
    expect(mockRouter.push).toHaveBeenCalledWith({ pathname: "/pages/workout/active/[id]", params: { id: "2", title: "Core" } });
  });
});

describe("Misafir: antrenman ve egzersiz detayi", () => {
  beforeEach(() => {
    mockParams = { id: "7", title: "Tam Vücut" };
    mockGetWorkoutDetail.mockResolvedValue({
      ...item(7, "Tam Vücut"),
      description: "Tüm vücudu çalıştıran temel program.",
      exercises: [
        {
          exerciseId: 11,
          name: "Squat",
          order: 1,
          sets: 3,
          reps: 12,
          restSeconds: 60,
          durationSeconds: null,
          videoUrl: null,
          imageUrl: "https://x/squat.png",
          description: "Bacak ve kalça egzersizi.",
          instructions: "Ayaklar omuz genişliğinde.",
        },
      ],
    });
  });

  it("aciklamayi, egzersizleri ve talimatlari gosterir", async () => {
    await render(<WorkoutPreviewRoute />);
    expect(await screen.findByText("Tüm vücudu çalıştıran temel program.")).toBeTruthy();
    expect(screen.getByText("1. Squat")).toBeTruthy();
    expect(screen.getByText("3 set · 12 tekrar · 60 sn dinlenme")).toBeTruthy();
    await act(async () => fireEvent.press(screen.getByTestId("preview-exercise-11")));
    expect(screen.getByText("Bacak ve kalça egzersizi.")).toBeTruthy();
    expect(screen.getByText("Ayaklar omuz genişliğinde.")).toBeTruthy();
  });

  it("Antrenmana başla misafirde giris ister; giristen sonra aktif antrenmana doner", async () => {
    await render(<WorkoutPreviewRoute />);
    await act(async () => fireEvent.press(await screen.findByText("Antrenmana başla")));
    expect(mockRouter.push).toHaveBeenCalledWith({
      pathname: "/pages/login",
      params: { reason: "startWorkout", returnTo: "/pages/workout/active/7" },
    });
    expect(mockRouter.replace).not.toHaveBeenCalled();
  });

  it("uyede dogrudan aktif antrenmana gecer", async () => {
    mockAuth.status = "signedIn";
    await render(<WorkoutPreviewRoute />);
    await act(async () => fireEvent.press(await screen.findByText("Antrenmana başla")));
    expect(mockRouter.replace).toHaveBeenCalledWith({ pathname: "/pages/workout/active/[id]", params: { id: "7", title: "Tam Vücut" } });
  });
});
