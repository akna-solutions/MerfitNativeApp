import { act, fireEvent, render, screen } from "@testing-library/react-native";

import { mockThemeValue } from "../../../../test/mockTheme";
import DashboardTab from "../../(tabs)/dashboard";
import Index from "../../../index";

const mockRouter = { push: jest.fn(), replace: jest.fn(), back: jest.fn(), navigate: jest.fn(), canGoBack: jest.fn(() => true) };
const mockAuth: { status: "loading" | "signedIn" | "signedOut" } = { status: "signedOut" };
const mockRedirect = jest.fn();

jest.mock("expo-router", () => {
  const React = jest.requireActual("react");
  return {
    useRouter: () => mockRouter,
    usePathname: () => "/pages/dashboard",
    useFocusEffect: (cb: () => void | (() => void)) => React.useEffect(cb, [cb]),
    Redirect: ({ href }: { href: string }) => {
      mockRedirect(href);
      return null;
    },
  };
});
jest.mock("../../../../services/api/workouts", () => ({
  getWorkouts: jest.fn(async () => ({
    items: [
      { id: 1, title: "Tam Vücut", tagline: null, durationMin: 30, difficulty: "Beginner", category: "Güç", muscleGroup: null, equipment: [], imageUrl: null, featured: true },
      { id: 2, title: "Core", tagline: null, durationMin: 20, difficulty: "Beginner", category: "Core", muscleGroup: null, equipment: [], imageUrl: null, featured: false },
    ],
  })),
}));
jest.mock("../../../../services/api/campaigns", () => ({ getCampaigns: jest.fn(async () => []) }));
jest.mock("../../../../shared/auth/AuthContext", () => ({ useAuth: () => mockAuth }));
jest.mock("../../../../shared/theme/ThemeContext", () => ({ useTheme: () => mockThemeValue }));
jest.mock("../../../../shared/profile/ProfileContext", () => ({ useProfile: () => ({ profile: {}, isLoaded: false }) }));
jest.mock("../DashboardScreen", () => {
  const { Text: RNText } = jest.requireActual("react-native");
  return { DashboardScreen: () => <RNText>Uye ana sayfasi</RNText> };
});
jest.mock("@expo/vector-icons", () => ({ Ionicons: Object.assign(() => null, { glyphMap: {} }) }));
jest.mock("react-native-safe-area-context", () => require("react-native-safe-area-context/jest/mock").default);
jest.mock("expo-linear-gradient", () => ({ LinearGradient: () => null }));
jest.mock("expo-image", () => {
  const { View } = jest.requireActual("react-native");
  return { Image: (props: object) => <View {...props} /> };
});

beforeEach(() => {
  jest.clearAllMocks();
  mockAuth.status = "signedOut";
});

describe("Uygulama acilisi ve ana sayfa", () => {
  it("karsilama ekrani yok: acilis dogrudan ana sayfaya yonlenir", async () => {
    await render(<Index />);
    expect(mockRedirect).toHaveBeenCalledWith("/pages/dashboard");
  });

  it("yeni (misafir) kullanici ana sayfada herkese acik icerigi gorur", async () => {
    await render(<DashboardTab />);
    expect(await screen.findByTestId("guest-home")).toBeTruthy();
    expect(await screen.findByText("Tam Vücut")).toBeTruthy();
    expect(screen.queryByText("Uye ana sayfasi")).toBeNull();
    expect(mockRouter.push).not.toHaveBeenCalled();
    expect(mockRouter.replace).not.toHaveBeenCalled();
  });

  it("misafir beslenme programina dokununca giris/kayit ekrani acilir", async () => {
    await render(<DashboardTab />);
    await act(async () => fireEvent.press(await screen.findByTestId("guest-entry-nutrition")));
    expect(mockRouter.push).toHaveBeenCalledWith({
      pathname: "/pages/login",
      params: { reason: "nutrition", returnTo: "/pages/nutrition" },
    });
  });

  it("uye kullanici kendi ana sayfasini gorur", async () => {
    mockAuth.status = "signedIn";
    await render(<DashboardTab />);
    expect(screen.getByText("Uye ana sayfasi")).toBeTruthy();
    expect(screen.queryByTestId("guest-home")).toBeNull();
  });

  it("oturum kontrolu surerken ne misafir ne uye ekrani cizilir", async () => {
    mockAuth.status = "loading";
    await render(<DashboardTab />);
    expect(screen.queryByTestId("guest-home")).toBeNull();
    expect(screen.queryByText("Uye ana sayfasi")).toBeNull();
  });
});
