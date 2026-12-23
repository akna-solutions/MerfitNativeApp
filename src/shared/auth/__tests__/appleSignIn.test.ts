/**
 * Sign in with Apple sarmalayicisi: yalnizca iOS, basari/vazgecme/hata eslemesi. Yerel modul jest'te taklit edilir;
 * platform modul yuklenirken okundugu icin her test modulu yeniden yukler.
 */
type Mod = typeof import("../appleSignIn");

const mockApple = {
  isAvailableAsync: jest.fn(async () => true),
  signInAsync: jest.fn(),
  AppleAuthenticationScope: { FULL_NAME: 0, EMAIL: 1 },
};

jest.mock("expo-apple-authentication", () => mockApple);

function load(os: "ios" | "android" = "ios"): Mod {
  let mod: Mod | undefined;
  jest.isolateModules(() => {
    jest.doMock("react-native", () => ({ Platform: { OS: os } }));
    mod = require("../appleSignIn") as Mod;
  });
  return mod!;
}

beforeEach(() => {
  jest.clearAllMocks();
  mockApple.isAvailableAsync.mockResolvedValue(true);
});

describe("appleSignIn", () => {
  it("is not available on Android", async () => {
    const mod = load("android");

    await expect(mod.isAppleSignInAvailable()).resolves.toBe(false);
    await expect(mod.requestAppleCredential()).rejects.toBeInstanceOf(mod.AppleSignInError);
    expect(mockApple.signInAsync).not.toHaveBeenCalled();
  });

  it("returns the identity token and the name Apple shares on first sign-in", async () => {
    const mod = load();
    mockApple.signInAsync.mockResolvedValue({
      identityToken: "token-1",
      fullName: { givenName: " Mert ", familyName: "Akpınar" },
    });

    const credential = await mod.requestAppleCredential();

    expect(credential).toMatchObject({ identityToken: "token-1", firstName: "Mert", lastName: "Akpınar" });
    expect(typeof credential!.issuedAt).toBe("number");
    expect(mockApple.signInAsync).toHaveBeenCalledWith({ requestedScopes: [0, 1] });
  });

  it("returns null names when Apple does not share them", async () => {
    const mod = load();
    mockApple.signInAsync.mockResolvedValue({ identityToken: "token-2", fullName: null });

    await expect(mod.requestAppleCredential()).resolves.toMatchObject({ firstName: null, lastName: null });
  });

  it("returns null when the user cancels", async () => {
    const mod = load();
    mockApple.signInAsync.mockRejectedValue(Object.assign(new Error("cancel"), { code: "ERR_REQUEST_CANCELED" }));

    await expect(mod.requestAppleCredential()).resolves.toBeNull();
  });

  it("maps other failures and missing tokens to a user-facing error", async () => {
    const mod = load();
    mockApple.signInAsync.mockRejectedValueOnce(new Error("boom"));
    await expect(mod.requestAppleCredential()).rejects.toBeInstanceOf(mod.AppleSignInError);

    mockApple.signInAsync.mockResolvedValueOnce({ identityToken: null });
    await expect(mod.requestAppleCredential()).rejects.toBeInstanceOf(mod.AppleSignInError);
  });
});
