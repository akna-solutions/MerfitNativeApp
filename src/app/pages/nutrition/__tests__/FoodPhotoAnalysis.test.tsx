import { act, fireEvent, render, screen, waitFor } from "@testing-library/react-native";
import * as ImagePicker from "expo-image-picker";
import { Linking } from "react-native";

import { ApiError, apiRequest, NetworkError } from "../../../../services/api/client";
import {
  analyzeFoodPhoto,
  confirmFoodAnalysis,
  getFoodAnalysisStatus,
  updateFoodAnalysisItems,
} from "../../../../services/api/foodAnalysis";
import { FoodAnalysisResult } from "../../../../services/api/types";
import { mockThemeValue } from "../../../../test/mockTheme";
import { searchFoods } from "../../../../services/api/foods";
import { AddMealModal } from "../components/AddMealModal";
import { FoodPhotoAnalysis } from "../components/FoodPhotoAnalysis";
import { buildUpdateRequest, computeTotals, MAX_PHOTO_DIMENSION, parseGrams, pickFoodPhoto, prepareFoodPhoto } from "../foodPhoto";

jest.mock("../../../../shared/theme/ThemeContext", () => ({ useTheme: () => mockThemeValue }));
jest.mock("@expo/vector-icons", () => ({ Ionicons: () => null }));
jest.mock("expo-image-picker", () => ({
  requestCameraPermissionsAsync: jest.fn(),
  requestMediaLibraryPermissionsAsync: jest.fn(),
  launchCameraAsync: jest.fn(),
  launchImageLibraryAsync: jest.fn(),
}));

const mockContext = { resize: jest.fn(), renderAsync: jest.fn(), release: jest.fn() };
const mockImage = { saveAsync: jest.fn(), release: jest.fn() };
jest.mock("expo-image-manipulator", () => ({
  SaveFormat: { JPEG: "jpeg", PNG: "png", WEBP: "webp" },
  ImageManipulator: { manipulate: jest.fn(() => mockContext) },
}));
jest.mock("react-native-safe-area-context", () => require("react-native-safe-area-context/jest/mock").default);
// Uygulama ici kamera: izin durumu ve cekim testten yonetilir; kamera hazir olunca onCameraReady cagrilir.
const mockCamera = {
  permission: { granted: true, canAskAgain: true } as { granted: boolean; canAskAgain: boolean } | null,
  requestPermission: jest.fn(),
  takePictureAsync: jest.fn(),
};
jest.mock("expo-camera", () => {
  const React = require("react");
  return {
    useCameraPermissions: () => [mockCamera.permission, mockCamera.requestPermission],
    CameraView: React.forwardRef((props: { onCameraReady?: () => void }, ref: unknown) => {
      React.useImperativeHandle(ref, () => ({ takePictureAsync: mockCamera.takePictureAsync }));
      React.useEffect(() => props.onCameraReady?.(), []);
      return null;
    }),
  };
});
jest.mock("../../../../services/api/foods", () => ({ searchFoods: jest.fn(), getFoodByBarcode: jest.fn() }));
jest.mock("../../../../services/api/nutrition", () => ({ logMealItem: jest.fn() }));
jest.mock("../../../../services/api/foodAnalysis", () => ({
  getFoodAnalysisStatus: jest.fn(),
  analyzeFoodPhoto: jest.fn(),
  confirmFoodAnalysis: jest.fn(),
  updateFoodAnalysisItems: jest.fn(),
}));

const picker = ImagePicker as jest.Mocked<typeof ImagePicker>;
const statusMock = getFoodAnalysisStatus as jest.MockedFunction<typeof getFoodAnalysisStatus>;
const analyzeMock = analyzeFoodPhoto as jest.MockedFunction<typeof analyzeFoodPhoto>;
const confirmMock = confirmFoodAnalysis as jest.MockedFunction<typeof confirmFoodAnalysis>;
const updateMock = updateFoodAnalysisItems as jest.MockedFunction<typeof updateFoodAnalysisItems>;
const searchMock = searchFoods as jest.MockedFunction<typeof searchFoods>;

const granted = { granted: true, canAskAgain: true, status: "granted", expires: "never" } as never;
const deniedForever = { granted: false, canAskAgain: false, status: "denied", expires: "never" } as never;

const baseItem = {
  englishName: null,
  cookingState: "cooked",
  isEstimate: true,
  possibleIngredients: [],
  mayContainHiddenFat: false,
  needsFoodSelection: false,
  isUserAdded: false,
  uncertainty: null,
};

const analysis: FoodAnalysisResult = {
  analysisId: 28,
  status: "analyzed",
  foodName: "Pilav ve tavuk",
  items: [
    {
      ...baseItem,
      itemId: 1,
      foodName: "Pirinç Pilavı",
      englishName: "rice pilaf",
      preparationMethod: "boiled",
      estimatedGrams: 200,
      minGrams: 150,
      maxGrams: 250,
      grams: 200,
      calories: 260,
      protein: 5.4,
      carbs: 56,
      fat: 0.6,
      per100g: { calories: 130, protein: 2.7, carbs: 28, fat: 0.3 },
      confidence: 0.9,
      confidenceLevel: "high",
      portionUncertainty: "low",
      needsPortionConfirmation: false,
      nutritionSource: "catalog",
      matchedFoodName: "Pirinç Pilavı",
      matchedFoodId: 9,
    },
    {
      ...baseItem,
      itemId: 2,
      foodName: "Tavuk sote",
      englishName: "chicken saute",
      preparationMethod: "sauteed",
      estimatedGrams: 150,
      minGrams: 90,
      maxGrams: 220,
      grams: 150,
      calories: 240,
      protein: 30,
      carbs: 6,
      fat: 10.5,
      per100g: { calories: 160, protein: 20, carbs: 4, fat: 7 },
      confidence: 0.5,
      confidenceLevel: "low",
      portionUncertainty: "high",
      needsPortionConfirmation: true,
      mayContainHiddenFat: true,
      nutritionSource: "usda",
      matchedFoodName: "Chicken, sauteed",
      uncertainty: "Sostaki yağ miktarı görünmüyor.",
    },
  ],
  totals: { grams: 350, calories: 500, protein: 35.4, carbs: 62, fat: 11.1 },
  confidence: 0.7,
  confidenceLevel: "medium",
  isEstimate: true,
  needsPortionConfirmation: true,
  needsFoodSelection: false,
  imageQuality: "good",
  clarificationQuestion: null,
  warnings: ["Tavuk sote porsiyonu belirsiz."],
  unidentifiedItems: ["kasedeki sos"],
  remainingAnalyses: 11,
  reused: false,
  confirmBefore: "2026-10-15T08:00:00Z",
  createdAt: "2026-10-14T08:00:00Z",
};

/** Eslesmeyen (besin degeri olmayan) kalem: kayit engellenir, katalogdan secim istenir. */
const unmatchedItem: FoodAnalysisResult["items"][number] = {
  ...baseItem,
  itemId: 3,
  foodName: "Ev yapımı sos",
  preparationMethod: "unknown",
  cookingState: "unknown",
  estimatedGrams: 30,
  minGrams: 15,
  maxGrams: 50,
  grams: 30,
  calories: null,
  protein: null,
  carbs: null,
  fat: null,
  per100g: null,
  confidence: 0.6,
  confidenceLevel: "medium",
  portionUncertainty: "medium",
  needsPortionConfirmation: false,
  nutritionSource: "none",
  needsFoodSelection: true,
};

async function renderScreen(onLogged = jest.fn()) {
  // Durum (kalan hak) istegi acilista cozulur; act icinde beklenir.
  await render(<FoodPhotoAnalysis mealType="Lunch" date="2026-10-14" onLogged={onLogged} onBack={jest.fn()} />);
  await act(async () => {});
  return onLogged;
}

async function openCamera() {
  await fireEvent.press(screen.getByTestId("food-photo-camera"));
}

/** "Fotoğraf çek" -> pencere icindeki kamera -> deklansor -> onizleme -> "Analiz et". */
async function pickFromCamera() {
  await openCamera();
  await fireEvent.press(screen.getByTestId("food-camera-shutter"));
  await fireEvent.press(screen.getByTestId("food-photo-analyze"));
}

async function renderResult(result: FoodAnalysisResult = analysis, onLogged = jest.fn()) {
  analyzeMock.mockResolvedValue(result);
  await renderScreen(onLogged);
  await pickFromCamera();
  await screen.findByTestId(`food-photo-item-${result.items[0].itemId}`);
  return onLogged;
}

beforeEach(() => {
  jest.clearAllMocks();
  mockCamera.permission = { granted: true, canAskAgain: true };
  mockCamera.takePictureAsync.mockResolvedValue({ uri: "file:///photo.jpg", width: 4032, height: 3024, format: "jpg" });
  statusMock.mockResolvedValue({ enabled: true, dataNotice: "Fotoğrafın Google Gemini'ye gönderilir.", dailyLimit: 15, remainingAnalyses: 12 });
  picker.requestCameraPermissionsAsync.mockResolvedValue(granted);
  picker.requestMediaLibraryPermissionsAsync.mockResolvedValue(granted);
  picker.launchCameraAsync.mockResolvedValue({ canceled: false, assets: [{ uri: "file:///photo.heic", width: 4032, height: 3024 }] } as never);
  picker.launchImageLibraryAsync.mockResolvedValue({ canceled: false, assets: [{ uri: "file:///gallery.png", width: 900, height: 1600 }] } as never);
  mockContext.resize.mockReturnValue(mockContext);
  mockContext.renderAsync.mockResolvedValue(mockImage);
  mockImage.saveAsync.mockResolvedValue({ uri: "file:///small.jpg", width: 1280, height: 960 });
});

describe("foodPhoto yardimcilari", () => {
  it("uzun kenari 1280 px'e indirir ve JPEG olarak sikistirir", async () => {
    const upload = await prepareFoodPhoto({ uri: "file:///photo.heic", width: 4032, height: 3024 });

    expect(mockContext.resize).toHaveBeenCalledWith({ width: MAX_PHOTO_DIMENSION });
    expect(mockImage.saveAsync).toHaveBeenCalledWith({ format: "jpeg", compress: 0.7 });
    expect(upload).toEqual({ uri: "file:///small.jpg", mimeType: "image/jpeg", fileName: "meal.jpg" });
    expect(mockImage.release).toHaveBeenCalled();
  });

  it("dikey fotografta yuksekligi sinirlar, kucuk fotografi buyutmez", async () => {
    await prepareFoodPhoto({ uri: "a", width: 900, height: 1600 });
    expect(mockContext.resize).toHaveBeenCalledWith({ height: MAX_PHOTO_DIMENSION });

    mockContext.resize.mockClear();
    await prepareFoodPhoto({ uri: "b", width: 800, height: 600 });
    expect(mockContext.resize).not.toHaveBeenCalled();
  });

  it("izin reddedilirse kamera acilmaz", async () => {
    picker.requestCameraPermissionsAsync.mockResolvedValue(deniedForever);

    await expect(pickFoodPhoto("camera")).resolves.toEqual({ status: "denied", source: "camera", canAskAgain: false });
    expect(picker.launchCameraAsync).not.toHaveBeenCalled();
  });

  it("gramaji ve toplamlari hesaplar", () => {
    expect(parseGrams("180,5")).toBe(180.5);
    expect(parseGrams("0")).toBeNull();
    expect(parseGrams("3001")).toBeNull();
    expect(parseGrams("abc")).toBeNull();

    const totals = computeTotals(analysis.items, { 1: 100, 2: 50 });
    expect(totals.calories).toBeCloseTo(130 + 80);
    expect(totals.protein).toBeCloseTo(2.7 + 10);
    // Gecersiz gramaj ve besin degeri olmayan kalem toplama katilmaz; deger uydurulmaz.
    expect(computeTotals(analysis.items, { 1: 100, 2: null }).calories).toBeCloseTo(130);
    const withUnmatched = computeTotals([...analysis.items, unmatchedItem], { 1: 100, 2: 50, 3: 30 });
    expect(withUnmatched.calories).toBeCloseTo(210);
    expect(withUnmatched.grams).toBe(150);
  });

  it("duzenleme govdesini guncel gramajlarla kurar; besin degeri gondermez", () => {
    const body = buildUpdateRequest(analysis.items, { 1: 180, 2: null }, { edit: { itemId: 2, name: "Tavuk haşlama" } });
    expect(body.items).toEqual([
      { itemId: 1, name: "Pirinç Pilavı", englishName: "rice pilaf", preparationMethod: "boiled", grams: 180, foodId: null },
      // Ad degisince eski Ingilizce ad tasinmaz; gecersiz gramajda sunucunun bildigi gramaj kullanilir.
      { itemId: 2, name: "Tavuk haşlama", englishName: null, preparationMethod: "sauteed", grams: 150, foodId: null },
    ]);
    expect(JSON.stringify(body)).not.toMatch(/calories|protein/);

    const removed = buildUpdateRequest(analysis.items, { 1: 200, 2: 150 }, { removeItemId: 1, add: { name: "Ayran", grams: 200 } });
    expect(removed.items.map((i) => i.itemId)).toEqual([2, undefined]);
    expect(removed.items[1]).toEqual({ name: "Ayran", englishName: null, grams: 200 });
  });
});

describe("FoodPhotoAnalysis", () => {
  it("analiz oncesi tahmin uyarisini ve kalan hakki gosterir, saglayici adini gostermez", async () => {
    await renderScreen();

    expect(await screen.findByText("Bugün kalan analiz hakkın: 12/15")).toBeTruthy();
    expect(screen.getByTestId("food-photo-notice").props.children).toBe(
      "Değerler tahminidir, tıbbi beslenme tavsiyesi yerine geçmez.",
    );
    expect(screen.queryByText(/Gemini/)).toBeNull();
  });

  it("kamera izni kalici reddedilirse uyarir, ayarlara yonlendirir ve yukleme yapmaz", async () => {
    mockCamera.permission = { granted: false, canAskAgain: false };
    const openSettings = jest.spyOn(Linking, "openSettings").mockResolvedValue(undefined);
    await renderScreen();

    await openCamera();

    expect(await screen.findByText("Fotoğraf çekmek için kamera izni gerekiyor.")).toBeTruthy();
    await fireEvent.press(screen.getByText("Ayarları aç"));
    expect(openSettings).toHaveBeenCalled();
    expect(analyzeMock).not.toHaveBeenCalled();
  });

  it("galeri izni reddedilirse uyarir", async () => {
    picker.requestMediaLibraryPermissionsAsync.mockResolvedValue({ granted: false, canAskAgain: true, status: "denied", expires: "never" } as never);
    await renderScreen();

    await fireEvent.press(screen.getByTestId("food-photo-library"));

    expect(await screen.findByText("Galeriden fotoğraf seçmek için fotoğraflara erişim izni gerekiyor.")).toBeTruthy();
    expect(screen.queryByText("Ayarları aç")).toBeNull();
    expect(analyzeMock).not.toHaveBeenCalled();
  });

  it("Fotoğraf çek pencere icinde kamerayi acar; vazgecilirse analiz yapilmaz", async () => {
    await renderScreen();

    await openCamera();
    expect(screen.getByTestId("food-camera-shutter")).toBeTruthy();
    expect(picker.launchCameraAsync).not.toHaveBeenCalled();

    await fireEvent.press(screen.getByText("Vazgeç"));

    expect(screen.getByTestId("food-photo-camera")).toBeTruthy();
    expect(mockCamera.takePictureAsync).not.toHaveBeenCalled();
    expect(analyzeMock).not.toHaveBeenCalled();
  });

  it("galeriden secilen fotograf da kucultulup analiz edilir", async () => {
    analyzeMock.mockResolvedValue(analysis);
    await renderScreen();

    await fireEvent.press(screen.getByTestId("food-photo-library"));

    // Once onizleme: kullanici "Analiz et"e basmadan yukleme yapilmaz.
    expect(screen.getByTestId("food-photo-preview")).toBeTruthy();
    expect(analyzeMock).not.toHaveBeenCalled();
    await fireEvent.press(screen.getByTestId("food-photo-analyze"));

    expect(mockContext.resize).toHaveBeenCalledWith({ height: MAX_PHOTO_DIMENSION });
    expect(analyzeMock).toHaveBeenCalledWith({ uri: "file:///small.jpg", mimeType: "image/jpeg", fileName: "meal.jpg" }, expect.anything());
  });

  it("onizlemede Yeniden çek kamerayi tekrar acar ve ilk fotografi yuklemez", async () => {
    await renderScreen();
    await openCamera();
    await fireEvent.press(screen.getByTestId("food-camera-shutter"));

    await fireEvent.press(screen.getByTestId("food-photo-retake"));
    expect(screen.getByTestId("food-camera-shutter")).toBeTruthy();
    expect(analyzeMock).not.toHaveBeenCalled();
  });

  it("kucultulmus JPEG'i yukler, yuklenirken bekleme gosterir ve sonuclari tek tek listeler", async () => {
    let resolve!: (value: FoodAnalysisResult) => void;
    analyzeMock.mockReturnValue(new Promise((r) => (resolve = r)));
    await renderScreen();

    await openCamera();
    await fireEvent.press(screen.getByTestId("food-camera-shutter"));
    // Analiz bitmeden beklenmez: istek askidayken bekleme ekrani gorunmeli.
    void fireEvent.press(screen.getByTestId("food-photo-analyze"));

    expect(await screen.findByTestId("food-photo-analyzing")).toBeTruthy();
    expect(mockCamera.takePictureAsync).toHaveBeenCalledTimes(1);
    expect(mockContext.resize).toHaveBeenCalledWith({ width: MAX_PHOTO_DIMENSION });
    expect(analyzeMock).toHaveBeenCalledWith({ uri: "file:///small.jpg", mimeType: "image/jpeg", fileName: "meal.jpg" }, expect.anything());

    await act(async () => resolve(analysis));

    expect(screen.getByText("Pilav ve tavuk")).toBeTruthy();
    expect(screen.getByTestId("food-photo-item-1")).toBeTruthy();
    expect(screen.getByTestId("food-photo-item-2")).toBeTruthy();
    expect(screen.getByTestId("food-photo-kcal-1").props.children).toBe("260 kcal");
    expect(screen.getByTestId("food-photo-kcal-2").props.children).toBe("240 kcal");
    expect(screen.getByText("500 kcal")).toBeTruthy();
    expect(screen.getByText(/Tanımlanamayanlar: kasedeki sos/)).toBeTruthy();
    expect(confirmMock).not.toHaveBeenCalled();
  });

  it("porsiyon degisince kalori ve toplam aninda guncellenir", async () => {
    analyzeMock.mockResolvedValue(analysis);
    await renderScreen();
    await pickFromCamera();
    await screen.findByTestId("food-photo-item-1");

    await fireEvent.changeText(screen.getByTestId("food-photo-grams-1"), "300");

    expect(screen.getByTestId("food-photo-kcal-1").props.children).toBe("390 kcal");
    expect(screen.getByText("630 kcal")).toBeTruthy();

    expect(screen.getByText("Öğüne kaydet · 630 kcal")).toBeTruthy();
    // Gramaj degisikligi yerelde hesaplanir; sunucuya duzenleme istegi gitmez.
    expect(updateMock).not.toHaveBeenCalled();
  });

  it("degerlerin tahmini oldugunu, kaynagi ve nitel guveni gosterir; yuzde gostermez", async () => {
    await renderResult();

    expect(screen.getByTestId("food-photo-source-1").props.children).toEqual(["MBFit besin kataloğu", " · Pirinç Pilavı"]);
    expect(screen.getByTestId("food-photo-source-2").props.children).toEqual(["USDA FoodData Central", " · Chicken, sauteed"]);
    expect(screen.getByText("Toplam (tahmini) · 350 g")).toBeTruthy();
    expect(screen.queryByText(/%/)).toBeNull();
    // Dusuk guvende gramaj kontrolu istenir (kaydi engellemez); gorunmeyen yag uyarilir.
    expect(screen.getByTestId("food-photo-check-2")).toBeTruthy();
    expect(screen.queryByTestId("food-photo-check-1")).toBeNull();
    expect(screen.getByText(/Görünmeyen yağ, sos ya da tereyağı kesin olarak bilinemez/)).toBeTruthy();
    expect(screen.getByText("Sostaki yağ miktarı görünmüyor.")).toBeTruthy();
    expect(screen.getByTestId("food-photo-save").props.accessibilityState).toEqual({ disabled: false });
  });

  it("bulanik fotograf ve belirsiz icerikte uyarir ve soru sorar", async () => {
    await renderResult({ ...analysis, imageQuality: "blurry", clarificationQuestion: "Çorba mercimek mi, ezogelin mi?" });

    expect(screen.getByText(/Fotoğraf net değil/)).toBeTruthy();
    expect(screen.getByTestId("food-photo-question")).toBeTruthy();
    expect(screen.getByText("Çorba mercimek mi, ezogelin mi?")).toBeTruthy();
  });

  it("yemek adini duzenleyince sunucuda yeniden hesaplatir", async () => {
    const renamed = {
      ...analysis,
      items: [analysis.items[0], { ...analysis.items[1], foodName: "Tavuk haşlama", preparationMethod: "boiled", per100g: { calories: 150, protein: 28, carbs: 0, fat: 3.5 } }],
    };
    updateMock.mockResolvedValue(renamed);
    await renderResult();

    await fireEvent.press(screen.getByTestId("food-photo-rename-2"));
    await fireEvent.changeText(screen.getByTestId("food-photo-name-input-2"), "Tavuk haşlama");
    await fireEvent.press(screen.getByTestId("food-photo-name-save-2"));

    expect(updateMock).toHaveBeenCalledWith(28, {
      items: [
        expect.objectContaining({ itemId: 1, name: "Pirinç Pilavı", grams: 200 }),
        expect.objectContaining({ itemId: 2, name: "Tavuk haşlama", englishName: null, grams: 150 }),
      ],
    });
    expect(screen.getByText("Tavuk haşlama")).toBeTruthy();
    expect(screen.getByTestId("food-photo-kcal-2").props.children).toBe("225 kcal");
    expect(confirmMock).not.toHaveBeenCalled();
  });

  it("pisirme yontemi secilince sunucuya gonderir", async () => {
    updateMock.mockResolvedValue(analysis);
    await renderResult();

    await fireEvent.press(screen.getByTestId("food-photo-prep-2-grilled"));

    expect(updateMock.mock.calls[0][1].items[1]).toEqual(expect.objectContaining({ itemId: 2, preparationMethod: "grilled" }));
  });

  it("kalem silinir ve yeni yiyecek eklenir", async () => {
    updateMock.mockResolvedValueOnce({ ...analysis, items: [analysis.items[0]] });
    const added = { ...analysis.items[0], itemId: 3, foodName: "Ayran", grams: 200, isUserAdded: true, per100g: { calories: 36, protein: 1.7, carbs: 2.6, fat: 2 } };
    updateMock.mockResolvedValueOnce({ ...analysis, items: [analysis.items[0], added] });
    await renderResult();

    await fireEvent.press(screen.getByTestId("food-photo-remove-2"));
    expect(updateMock.mock.calls[0][1].items.map((i) => i.itemId)).toEqual([1]);
    expect(screen.queryByTestId("food-photo-item-2")).toBeNull();

    await fireEvent.press(screen.getByTestId("food-photo-add"));
    await fireEvent.changeText(screen.getByTestId("food-photo-add-name"), "Ayran");
    await fireEvent.changeText(screen.getByTestId("food-photo-add-grams"), "200");
    await fireEvent.press(screen.getByTestId("food-photo-add-submit"));

    expect(updateMock.mock.calls[1][1].items[1]).toEqual({ name: "Ayran", englishName: null, grams: 200 });
    expect(screen.getByTestId("food-photo-kcal-3").props.children).toBe("72 kcal");
    expect(screen.queryByTestId("food-photo-add-form")).toBeNull();
  });

  it("besin degeri bulunamayan kalemde deger uydurmaz, kaydi engeller ve katalogdan secim ister", async () => {
    const selected = { ...unmatchedItem, nutritionSource: "catalog" as const, needsFoodSelection: false, matchedFoodName: "Domates sosu", matchedFoodId: 44, per100g: { calories: 30, protein: 1.5, carbs: 5, fat: 0.2 } };
    updateMock.mockResolvedValue({ ...analysis, items: [analysis.items[0], selected] });
    searchMock.mockResolvedValue({ items: [{ id: 44, name: "Domates sosu", brand: null, servingSize: 100, servingUnit: "g", calories: 30, protein: 1.5, carbs: 5, fat: 0.2, imageUrl: null }], totalCount: 1, page: 1, pageSize: 8 } as never);
    await renderResult({ ...analysis, needsFoodSelection: true, items: [analysis.items[0], unmatchedItem] });

    expect(screen.getByTestId("food-photo-kcal-3").props.children).toBe("-");
    expect(screen.getByTestId("food-photo-missing")).toBeTruthy();
    expect(screen.getByTestId("food-photo-save").props.accessibilityState).toEqual({ disabled: true });

    await fireEvent.press(screen.getByTestId("food-photo-select-3"));
    await act(async () => {
      await new Promise((r) => setTimeout(r, 350));
    });
    await fireEvent.press(await screen.findByTestId("food-photo-search-44"));

    expect(updateMock.mock.calls[0][1].items[1]).toEqual(expect.objectContaining({ itemId: 3, foodId: 44 }));
    expect(screen.getByTestId("food-photo-kcal-3").props.children).toBe("9 kcal");
    expect(screen.queryByTestId("food-photo-missing")).toBeNull();
    expect(screen.getByTestId("food-photo-save").props.accessibilityState).toEqual({ disabled: false });
  });

  it("duzenleme hatasini gosterir, onaylanmis analiz yeniden kaydedilemez", async () => {
    updateMock.mockRejectedValue(new ApiError(409, "Bu analiz zaten öğüne kaydedildi."));
    await renderResult();

    await fireEvent.press(screen.getByTestId("food-photo-remove-2"));
    expect(screen.getByText("Bu analiz zaten öğüne kaydedildi.")).toBeTruthy();
    expect(screen.getByTestId("food-photo-item-2")).toBeTruthy();
  });

  it("daha once kaydedilmis ya da tekrar kullanilan analizi belirtir", async () => {
    await renderResult({ ...analysis, status: "confirmed", reused: true });

    expect(screen.getByTestId("food-photo-reused")).toBeTruthy();
    expect(screen.getByTestId("food-photo-confirmed")).toBeTruthy();
    expect(screen.getByTestId("food-photo-save").props.accessibilityState).toEqual({ disabled: true });
  });

  it("ogun turu degistirilerek kaydedilir", async () => {
    confirmMock.mockResolvedValue({ analysisId: 28, alreadyLogged: false, entries: [] });
    await renderResult();

    await fireEvent.press(screen.getByTestId("food-photo-meal-Snack"));
    await fireEvent.press(screen.getByTestId("food-photo-save"));

    expect(confirmMock).toHaveBeenCalledWith(28, expect.objectContaining({ mealType: "Snack" }));
  });

  it("porsiyon onayi zorunlu degil; gecersiz gramajla kaydetmez, duzeltilince kaydeder", async () => {
    analyzeMock.mockResolvedValue(analysis);
    confirmMock.mockResolvedValue({
      analysisId: 28,
      alreadyLogged: false,
      entries: [
        { id: 91, type: "Öğle Yemeği", name: "Pirinç Pilavı", calories: 234 },
        { id: 92, type: "Öğle Yemeği", name: "Tavuk sote", calories: 192 },
      ],
    });
    const onLogged = await renderScreen();
    await pickFromCamera();
    await screen.findByTestId("food-photo-item-1");

    // Belirsiz porsiyon icin zorunlu onay yok (yalnizca uyari); gecersiz gramaj kaydi engeller.
    expect(screen.getByTestId("food-photo-save").props.accessibilityState).toEqual({ disabled: false });

    await fireEvent.changeText(screen.getByTestId("food-photo-grams-1"), "0");
    await fireEvent.press(screen.getByTestId("food-photo-save"));
    expect(confirmMock).not.toHaveBeenCalled();

    await fireEvent.changeText(screen.getByTestId("food-photo-grams-1"), "180");
    await fireEvent.changeText(screen.getByTestId("food-photo-grams-2"), "120");
    await fireEvent.press(screen.getByTestId("food-photo-save"));

    expect(confirmMock).toHaveBeenCalledTimes(1);
    expect(confirmMock).toHaveBeenCalledWith(28, {
      date: "2026-10-14",
      mealType: "Lunch",
      items: [{ itemId: 1, grams: 180 }, { itemId: 2, grams: 120 }],
    });
    expect(onLogged).toHaveBeenCalledWith([
      { id: "91", type: "Öğle Yemeği", name: "Pirinç Pilavı", calories: 234 },
      { id: "92", type: "Öğle Yemeği", name: "Tavuk sote", calories: 192 },
    ]);
  });

  it("kayit basarisiz olursa hata gosterir ve kayit eklenmez", async () => {
    analyzeMock.mockResolvedValue({ ...analysis, items: [analysis.items[0]] });
    confirmMock.mockRejectedValue(new ApiError(400, "Bu analizin kaydetme süresi doldu. Lütfen yeni bir fotoğraf çek."));
    const onLogged = await renderScreen();
    await pickFromCamera();
    await screen.findByTestId("food-photo-item-1");

    await fireEvent.press(screen.getByTestId("food-photo-save"));

    expect(screen.getByText("Bu analizin kaydetme süresi doldu. Lütfen yeni bir fotoğraf çek.")).toBeTruthy();
    expect(onLogged).not.toHaveBeenCalled();
  });

  it("analiz hatasinda Turkce mesaj ve tekrar dene gosterir; tekrar denemede ayni fotografi yukler", async () => {
    analyzeMock.mockRejectedValueOnce(new ApiError(503, "Fotoğraf analizi şu anda yapılamıyor. Lütfen biraz sonra tekrar dene."));
    analyzeMock.mockResolvedValueOnce(analysis);
    const onLogged = await renderScreen();
    await pickFromCamera();

    expect(await screen.findByText("Fotoğraf analizi şu anda yapılamıyor. Lütfen biraz sonra tekrar dene.")).toBeTruthy();
    expect(onLogged).not.toHaveBeenCalled();

    await fireEvent.press(screen.getByText("Tekrar dene"));

    expect(analyzeMock).toHaveBeenCalledTimes(2);
    expect(analyzeMock.mock.calls[1][0]).toEqual(analyzeMock.mock.calls[0][0]);
    expect(screen.getByTestId("food-photo-item-1")).toBeTruthy();
    expect(mockCamera.takePictureAsync).toHaveBeenCalledTimes(1);
  });

  it("yemek bulunamadi gibi dogrulama hatalarinda tekrar dene yerine yeni fotograf ister", async () => {
    analyzeMock.mockRejectedValue(new ApiError(400, "Fotoğrafta yemek bulunamadı."));
    await renderScreen();
    await pickFromCamera();

    expect(await screen.findByText("Fotoğrafta yemek bulunamadı.")).toBeTruthy();
    expect(screen.queryByText("Tekrar dene")).toBeNull();
    await fireEvent.press(screen.getByText("Başka fotoğraf seç"));
    expect(screen.getByTestId("food-photo-camera")).toBeTruthy();
  });

  it("ag hatasini anlasilir mesaja cevirir", async () => {
    analyzeMock.mockRejectedValue(new NetworkError());
    await renderScreen();
    await pickFromCamera();

    expect(await screen.findByText(/Sunucuya ulaşılamadı ya da analiz çok uzun sürdü/)).toBeTruthy();
    expect(screen.getByText("Tekrar dene")).toBeTruthy();
  });

  it("kota dolduysa fotograf secimini kapatir", async () => {
    statusMock.mockResolvedValue({ enabled: true, dataNotice: "x", dailyLimit: 15, remainingAnalyses: 0 });
    await renderScreen();

    expect(await screen.findByText(/Bugünlük fotoğraf analizi hakkın doldu/)).toBeTruthy();
    expect(screen.queryByTestId("food-photo-camera")).toBeNull();
  });
});

describe("AddMealModal fotograf adimi", () => {
  it("kamera dugmesi fotograf akisini acar ve onaylanan kayitlari ogun turu ve tarihle bildirir", async () => {
    (searchFoods as jest.Mock).mockResolvedValue({ items: [] });
    analyzeMock.mockResolvedValue({ ...analysis, items: [analysis.items[0]] });
    confirmMock.mockResolvedValue({ analysisId: 28, alreadyLogged: false, entries: [{ id: 91, type: "Akşam Yemeği", name: "Pirinç Pilavı", calories: 260 }] });
    const onLogged = jest.fn();
    await render(
      <AddMealModal visible mealType="Akşam Yemeği" selectedDate={new Date(2026, 9, 13)} onLogged={onLogged} onClose={jest.fn()} />,
    );
    await act(async () => {});

    await fireEvent.press(screen.getByTestId("add-meal-photo"));
    await act(async () => {});
    await pickFromCamera();
    await screen.findByTestId("food-photo-item-1");
    await fireEvent.press(screen.getByTestId("food-photo-save"));

    expect(confirmMock).toHaveBeenCalledWith(28, expect.objectContaining({ mealType: "Dinner", date: "2026-10-13" }));
    expect(onLogged).toHaveBeenCalledWith([{ id: "91", type: "Akşam Yemeği", name: "Pirinç Pilavı", calories: 260 }]);
  });
});

describe("apiRequest FormData", () => {
  it("multipart govdeyi JSON'a cevirmez ve Content-Type'i fetch'e birakir", async () => {
    const fetchMock = jest.fn().mockResolvedValue({ ok: true, status: 200, text: async () => "{}" });
    const original = globalThis.fetch;
    globalThis.fetch = fetchMock as never;
    try {
      const form = new FormData();
      await apiRequest("/api/food-analysis/analyze", { method: "POST", body: form, skipAuth: true });

      const init = fetchMock.mock.calls[0][1];
      expect(init.body).toBe(form);
      expect(init.headers["Content-Type"]).toBeUndefined();
    } finally {
      globalThis.fetch = original;
    }
  });
});
