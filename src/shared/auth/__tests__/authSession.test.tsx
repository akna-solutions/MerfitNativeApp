import { act, render, screen, waitFor } from "@testing-library/react-native";
import { Text } from "react-native";

import { AuthProvider, useAuth } from "../AuthContext";

const mockGetStoredTokens = jest.fn();
const mockLogin = jest.fn();
const mockLogout = jest.fn(async () => undefined);

jest.mock("../../../services/api/tokenStorage", () => ({ getStoredTokens: () => mockGetStoredTokens() }));
jest.mock("../../../services/api/auth", () => ({
  login: (request: unknown) => mockLogin(request),
  logout: () => mockLogout(),
}));
jest.mock("../../notifications/pushRegistration", () => ({ deactivateStoredPushToken: jest.fn(async () => undefined) }));
jest.mock("../googleSignIn", () => ({ signOutFromGoogle: jest.fn(async () => undefined) }));

const probe: { auth: ReturnType<typeof useAuth> | null } = { auth: null };
function Probe() {
  probe.auth = useAuth();
  return <Text testID="status">{probe.auth.status}</Text>;
}

beforeEach(() => {
  jest.clearAllMocks();
  probe.auth = null;
});

describe("Oturum durumu (misafir / uye)", () => {
  it("token yoksa misafir olarak baslar", async () => {
    mockGetStoredTokens.mockResolvedValue(null);
    await render(
      <AuthProvider>
        <Probe />
      </AuthProvider>,
    );
    await waitFor(() => expect(screen.getByTestId("status").props.children).toBe("signedOut"));
    expect(probe.auth?.isGuest).toBe(true);
    expect(probe.auth?.isAuthenticated).toBe(false);
  });

  it("kayitli token varsa uygulama yeniden acildiginda oturum devam eder", async () => {
    mockGetStoredTokens.mockResolvedValue({ accessToken: "a", refreshToken: "r" });
    await render(
      <AuthProvider>
        <Probe />
      </AuthProvider>,
    );
    await waitFor(() => expect(screen.getByTestId("status").props.children).toBe("signedIn"));
    expect(probe.auth?.isAuthenticated).toBe(true);
  });

  it("giris yapinca uye olur; cikis yapinca misafir moduna doner", async () => {
    mockGetStoredTokens.mockResolvedValue(null);
    mockLogin.mockResolvedValue({ name: "Ada", email: "ada@test.local", username: "ada", emailConfirmed: true });
    await render(
      <AuthProvider>
        <Probe />
      </AuthProvider>,
    );
    await waitFor(() => expect(probe.auth?.status).toBe("signedOut"));

    await act(async () => {
      await probe.auth?.login({ emailOrUsername: "ada", password: "secret1" });
    });
    expect(probe.auth?.status).toBe("signedIn");

    await act(async () => {
      await probe.auth?.logout();
    });
    expect(probe.auth?.status).toBe("signedOut");
    expect(probe.auth?.isGuest).toBe(true);
  });

  it("misafirde forceSignOut oturum surumunu artirmaz (herkese acik istek 401 donse bile dongu olmaz)", async () => {
    mockGetStoredTokens.mockResolvedValue(null);
    await render(
      <AuthProvider>
        <Probe />
      </AuthProvider>,
    );
    await waitFor(() => expect(probe.auth?.status).toBe("signedOut"));
    const before = probe.auth?.sessionVersion;
    await act(async () => {
      probe.auth?.forceSignOut();
    });
    expect(probe.auth?.sessionVersion).toBe(before);
  });
});
