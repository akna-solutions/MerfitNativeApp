import { render, waitFor } from "@testing-library/react-native";

import { ThemeProvider, useTheme } from "../ThemeContext";

const mockAuth: { status: "loading" | "signedIn" | "signedOut" } = { status: "signedOut" };
let mockStoredMode: "light" | "dark" | "system" | null = null;

jest.mock("../../auth/AuthContext", () => ({ useAuth: () => mockAuth }));
jest.mock("../../profile/ProfileContext", () => ({
  useProfile: () => ({ profile: { appearance: "dark" }, updateProfile: jest.fn(), isLoading: false, isLoaded: false, error: null }),
}));
jest.mock("../../../services/theme/themeStorage", () => ({
  getStoredThemeMode: jest.fn(async () => mockStoredMode),
  setStoredThemeMode: jest.fn(async () => undefined),
  clearStoredThemeMode: jest.fn(async () => undefined),
}));
jest.mock("react-native/Libraries/Utilities/useColorScheme", () => ({ __esModule: true, default: () => "dark" }));

const probe: { theme: ReturnType<typeof useTheme> | null } = { theme: null };
function Probe() {
  probe.theme = useTheme();
  return null;
}

beforeEach(() => {
  probe.theme = null;
  mockStoredMode = null;
});

describe("Misafir modunda tema", () => {
  it("cihaz koyu temada olsa bile misafir acik temayi gorur", async () => {
    mockAuth.status = "signedOut";
    await render(
      <ThemeProvider>
        <Probe />
      </ThemeProvider>,
    );
    await waitFor(() => expect(probe.theme?.isDark).toBe(false));
    expect(probe.theme?.resolvedScheme).toBe("light");
    expect(probe.theme?.mode).toBe("light");
  });

  it("uye kendi tercihini kullanir (kayitli koyu tema)", async () => {
    mockAuth.status = "signedIn";
    mockStoredMode = "dark";
    await render(
      <ThemeProvider>
        <Probe />
      </ThemeProvider>,
    );
    await waitFor(() => expect(probe.theme?.isDark).toBe(true));
  });
});
