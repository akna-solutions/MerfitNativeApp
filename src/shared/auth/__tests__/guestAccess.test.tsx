import { act, fireEvent, render, screen } from "@testing-library/react-native";
import { Text } from "react-native";

import { mockThemeValue } from "../../../test/mockTheme";
import { loginHref, registerHref, sanitizeReturnTo, useRequireAuth } from "../access";
import { AuthGate } from "../AuthGate";
import { goToDashboardAfterAuth } from "../navigation";

const mockRouter = {
  push: jest.fn(),
  replace: jest.fn(),
  back: jest.fn(),
  navigate: jest.fn(),
  canGoBack: jest.fn(() => true),
  canDismiss: jest.fn(() => false),
  dismissAll: jest.fn(),
};
let mockPathname = "/pages/nutrition";
const mockAuth: { status: "loading" | "signedIn" | "signedOut" } = { status: "signedOut" };

jest.mock("expo-router", () => ({ useRouter: () => mockRouter, usePathname: () => mockPathname }));
jest.mock("../AuthContext", () => ({ useAuth: () => mockAuth }));
jest.mock("../../theme/ThemeContext", () => ({ useTheme: () => mockThemeValue }));
jest.mock("@expo/vector-icons", () => ({ Ionicons: Object.assign(() => null, { glyphMap: {} }) }));
jest.mock("react-native-safe-area-context", () => require("react-native-safe-area-context/jest/mock").default);

beforeEach(() => {
  jest.clearAllMocks();
  mockAuth.status = "signedOut";
  mockPathname = "/pages/nutrition";
  mockRouter.canDismiss.mockReturnValue(false);
});

describe("sanitizeReturnTo", () => {
  it("yalnizca uygulama ici sayfalari kabul eder", () => {
    expect(sanitizeReturnTo("/pages/store/checkout")).toBe("/pages/store/checkout");
    expect(sanitizeReturnTo("/pages/workout/active/5")).toBe("/pages/workout/active/5");
    expect(sanitizeReturnTo("https://evil.example")).toBeNull();
    expect(sanitizeReturnTo("//evil.example")).toBeNull();
    expect(sanitizeReturnTo("/pages/../x")).toBeNull();
    expect(sanitizeReturnTo(undefined)).toBeNull();
  });

  it("giris/kayit ekranlarina geri donusu engeller (dongu olmasin)", () => {
    expect(sanitizeReturnTo("/pages/login")).toBeNull();
    expect(sanitizeReturnTo("/pages/onboarding?mode=fitness")).toBeNull();
    expect(sanitizeReturnTo("/pages/auth/verify-email")).toBeNull();
  });

  it("login ve kayit rotalari neden ve donus adresini tasir", () => {
    expect(loginHref({ reason: "nutrition", returnTo: "/pages/nutrition" })).toEqual({
      pathname: "/pages/login",
      params: { reason: "nutrition", returnTo: "/pages/nutrition" },
    });
    expect(registerHref({ reason: "order", returnTo: "https://x" })).toEqual({ pathname: "/pages/onboarding", params: { reason: "order" } });
  });
});

function RequireAuthProbe({ action }: { action: () => void }) {
  const requireAuth = useRequireAuth();
  return (
    <Text testID="probe" onPress={() => requireAuth("nutrition", action, { returnTo: "/pages/nutrition" })}>
      probe
    </Text>
  );
}

describe("useRequireAuth", () => {
  it("uye kullanicida eylemi dogrudan calistirir", async () => {
    mockAuth.status = "signedIn";
    const action = jest.fn();
    await render(<RequireAuthProbe action={action} />);
    await act(async () => fireEvent.press(screen.getByTestId("probe")));
    expect(action).toHaveBeenCalledTimes(1);
    expect(mockRouter.push).not.toHaveBeenCalled();
  });

  it("misafirde eylemi calistirmaz, nedeniyle login ekranini acar", async () => {
    const action = jest.fn();
    await render(<RequireAuthProbe action={action} />);
    await act(async () => fireEvent.press(screen.getByTestId("probe")));
    expect(action).not.toHaveBeenCalled();
    expect(mockRouter.push).toHaveBeenCalledWith({
      pathname: "/pages/login",
      params: { reason: "nutrition", returnTo: "/pages/nutrition" },
    });
  });

  it("oturum kontrolu surerken hicbir sey yapmaz (gereksiz ekran gecisi yok)", async () => {
    mockAuth.status = "loading";
    const action = jest.fn();
    await render(<RequireAuthProbe action={action} />);
    await act(async () => fireEvent.press(screen.getByTestId("probe")));
    expect(action).not.toHaveBeenCalled();
    expect(mockRouter.push).not.toHaveBeenCalled();
  });
});

describe("AuthGate", () => {
  it("uyede ekranin kendisini gosterir", async () => {
    mockAuth.status = "signedIn";
    await render(
      <AuthGate reason="nutrition">
        <Text>Beslenme icerigi</Text>
      </AuthGate>,
    );
    expect(screen.getByText("Beslenme icerigi")).toBeTruthy();
    expect(screen.queryByTestId("auth-gate")).toBeNull();
  });

  it("misafirde icerigi gizler, nedeni gosterir; login'e kendiliginden atmaz", async () => {
    await render(
      <AuthGate reason="nutrition">
        <Text>Beslenme icerigi</Text>
      </AuthGate>,
    );
    expect(screen.queryByText("Beslenme icerigi")).toBeNull();
    expect(screen.getByText("Sana özel beslenme programını görmek için giriş yap veya ücretsiz hesap oluştur.")).toBeTruthy();
    expect(mockRouter.push).not.toHaveBeenCalled();
    expect(mockRouter.replace).not.toHaveBeenCalled();
  });

  it("Giriş yap ve Ücretsiz hesap oluştur bu ekrana geri donecek sekilde acilir", async () => {
    mockPathname = "/pages/store/checkout";
    await render(
      <AuthGate reason="order">
        <Text>Odeme</Text>
      </AuthGate>,
    );
    await act(async () => fireEvent.press(screen.getByText("Giriş yap")));
    expect(mockRouter.push).toHaveBeenLastCalledWith({ pathname: "/pages/login", params: { reason: "order", returnTo: "/pages/store/checkout" } });
    await act(async () => fireEvent.press(screen.getByText("Ücretsiz hesap oluştur")));
    expect(mockRouter.push).toHaveBeenLastCalledWith({
      pathname: "/pages/onboarding",
      params: { reason: "order", returnTo: "/pages/store/checkout" },
    });
  });
});

describe("goToDashboardAfterAuth", () => {
  it("donus adresi yoksa gecmisi temizleyip ana sayfaya gecer (mevcut davranis)", () => {
    mockRouter.canDismiss.mockReturnValue(true);
    goToDashboardAfterAuth(mockRouter);
    expect(mockRouter.dismissAll).toHaveBeenCalled();
    expect(mockRouter.replace).toHaveBeenCalledWith("/pages/dashboard");
  });

  it("misafirin istedigi ozellik varsa giris ekranini onunla degistirir", () => {
    goToDashboardAfterAuth(mockRouter, { returnTo: "/pages/store/checkout" });
    expect(mockRouter.replace).toHaveBeenCalledWith("/pages/store/checkout");
    expect(mockRouter.dismissAll).not.toHaveBeenCalled();
  });

  it("gecmis temizlenmisse (e-posta dogrulama) altina ana sekmeyi koyup ozelligi acar", () => {
    mockRouter.canDismiss.mockReturnValue(true);
    goToDashboardAfterAuth(mockRouter, { returnTo: "/pages/store/write-review/4", stackCleared: true });
    expect(mockRouter.replace).toHaveBeenCalledWith("/pages/store");
    expect(mockRouter.push).toHaveBeenCalledWith("/pages/store/write-review/4");
  });

  it("hedef bir sekmeyse dogrudan o sekmeye gecer", () => {
    goToDashboardAfterAuth(mockRouter, { returnTo: "/pages/nutrition", stackCleared: true });
    expect(mockRouter.replace).toHaveBeenCalledWith("/pages/nutrition");
    expect(mockRouter.push).not.toHaveBeenCalled();
  });
});
