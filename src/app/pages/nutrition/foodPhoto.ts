import { ImageManipulator, SaveFormat } from "expo-image-manipulator";
import * as ImagePicker from "expo-image-picker";

import { ApiError, NetworkError } from "../../../services/api/client";
import { FoodPhotoUpload } from "../../../services/api/foodAnalysis";
import {
  ApiMealType,
  FoodAnalysisConfidenceLevel,
  FoodAnalysisItem,
  FoodAnalysisNutrients,
  FoodAnalysisNutritionSource,
  UpdateFoodAnalysisItemsRequest,
} from "../../../services/api/types";

/** Yuklemeden once fotografin uzun kenari bu boyuta indirilir; yemek tanima icin yeterli, yukleme kucuk kalir. */
export const MAX_PHOTO_DIMENSION = 1280;
export const PHOTO_JPEG_QUALITY = 0.7;
/** Sunucunun kabul ettigi gramaj araligi (ConfirmFoodAnalysisItem). */
export const MIN_GRAMS = 1;
export const MAX_GRAMS = 3000;

export type PhotoSource = "camera" | "library";

export type PickPhotoResult =
  | { status: "picked"; uri: string; width: number; height: number }
  | { status: "canceled" }
  | { status: "denied"; source: PhotoSource; canAskAgain: boolean };

/** Izni ister ve kamerayi ya da galeriyi acar. Izin reddedilirse fotograf secilmez. */
export async function pickFoodPhoto(source: PhotoSource): Promise<PickPhotoResult> {
  const permission =
    source === "camera"
      ? await ImagePicker.requestCameraPermissionsAsync()
      : await ImagePicker.requestMediaLibraryPermissionsAsync();
  if (!permission.granted) {
    return { status: "denied", source, canAskAgain: permission.canAskAgain };
  }

  // Kirpma kapali: tabagin tamami (porsiyon referansi) gorunsun. Kalite burada degil, yeniden boyutlandirmada dusurulur.
  const options: ImagePicker.ImagePickerOptions = { mediaTypes: ["images"], allowsEditing: false, quality: 1, exif: false };
  const result =
    source === "camera" ? await ImagePicker.launchCameraAsync(options) : await ImagePicker.launchImageLibraryAsync(options);
  const asset = result.canceled ? undefined : result.assets[0];
  if (!asset) return { status: "canceled" };
  return { status: "picked", uri: asset.uri, width: asset.width, height: asset.height };
}

/** Uzun kenari MAX_PHOTO_DIMENSION'a indirir (buyutmez) ve JPEG olarak sikistirir. HEIC/PNG de JPEG'e cevrilir. */
export async function prepareFoodPhoto(photo: { uri: string; width: number; height: number }): Promise<FoodPhotoUpload> {
  const context = ImageManipulator.manipulate(photo.uri);
  const longest = Math.max(photo.width, photo.height);
  if (longest > MAX_PHOTO_DIMENSION) {
    context.resize(photo.width >= photo.height ? { width: MAX_PHOTO_DIMENSION } : { height: MAX_PHOTO_DIMENSION });
  }
  const image = await context.renderAsync();
  try {
    const saved = await image.saveAsync({ format: SaveFormat.JPEG, compress: PHOTO_JPEG_QUALITY });
    return { uri: saved.uri, mimeType: "image/jpeg", fileName: "meal.jpg" };
  } finally {
    image.release();
    context.release();
  }
}

/** "180", "180,5" ve "180.5" girislerini sayiya cevirir; gecersizse null. */
export function parseGrams(text: string): number | null {
  const value = Number(text.replace(",", ".").trim());
  return Number.isFinite(value) && value >= MIN_GRAMS && value <= MAX_GRAMS ? value : null;
}

/** 100 g degerlerinden verilen gramaj icin besin degerleri. */
export function nutrientsFor(per100g: FoodAnalysisNutrients, grams: number): FoodAnalysisNutrients {
  const factor = grams / 100;
  return {
    calories: per100g.calories * factor,
    protein: per100g.protein * factor,
    carbs: per100g.carbs * factor,
    fat: per100g.fat * factor,
  };
}

/**
 * Kalemlerin kullanicinin girdigi gramajlara gore toplami. Besin degeri olmayan (eslesmeyen) ya da gramaji gecersiz
 * kalemler toplama katilmaz; degerler sunucunun verdigi 100 g degerlerinden hesaplanir, uydurulmaz.
 */
export function computeTotals(
  items: FoodAnalysisItem[],
  grams: Record<number, number | null>,
): FoodAnalysisNutrients & { grams: number } {
  const totals = { grams: 0, calories: 0, protein: 0, carbs: 0, fat: 0 };
  for (const item of items) {
    const value = grams[item.itemId];
    if (value == null || !item.per100g) continue;
    const n = nutrientsFor(item.per100g, value);
    totals.grams += value;
    totals.calories += n.calories;
    totals.protein += n.protein;
    totals.carbs += n.carbs;
    totals.fat += n.fat;
  }
  return totals;
}

/** Kullaniciya sunulan pisirme yontemleri (sunucu degerleri). */
export const PREPARATION_OPTIONS: { value: string; label: string }[] = [
  { value: "raw", label: "Çiğ" },
  { value: "boiled", label: "Haşlama" },
  { value: "grilled", label: "Izgara" },
  { value: "fried", label: "Kızartma" },
  { value: "baked", label: "Fırın" },
  { value: "roasted", label: "Kavurma" },
  { value: "steamed", label: "Buğulama" },
  { value: "sauteed", label: "Sote" },
  { value: "stewed", label: "Sulu yemek" },
];

export function preparationLabel(value: string | null | undefined): string | null {
  return PREPARATION_OPTIONS.find((o) => o.value === value)?.label ?? null;
}

export const NUTRITION_SOURCE_LABELS: Record<FoodAnalysisNutritionSource, string> = {
  catalog: "MBFit besin kataloğu",
  usda: "USDA FoodData Central",
  open_food_facts: "Open Food Facts",
  none: "Besin değeri bulunamadı",
};

/** Yuzde gosterilmez: nitel guven duzeyi. */
export const CONFIDENCE_LABELS: Record<FoodAnalysisConfidenceLevel, string> = {
  high: "Tanıma güveni yüksek",
  medium: "Tanıma güveni orta",
  low: "Tanıma güveni düşük",
};

export const MEAL_TYPE_OPTIONS: { value: ApiMealType; label: string }[] = [
  { value: "Breakfast", label: "Kahvaltı" },
  { value: "Lunch", label: "Öğle yemeği" },
  { value: "Dinner", label: "Akşam yemeği" },
  { value: "Snack", label: "Ara öğün" },
];

export type ItemEdit = {
  itemId?: number;
  name?: string;
  englishName?: string | null;
  preparationMethod?: string | null;
  foodId?: number | null;
};

/**
 * PUT govdesini olusturur: mevcut kalemler (silinenler haric) guncel gramajlariyla, istege bagli tek bir degisiklik
 * ve yeni kalemlerle birlikte gonderilir. Gecersiz gramajda sunucunun son bildigi gramaj kullanilir.
 */
export function buildUpdateRequest(
  items: FoodAnalysisItem[],
  grams: Record<number, number | null>,
  options: { removeItemId?: number; edit?: ItemEdit; add?: { name: string; grams: number; englishName?: string | null } } = {},
): UpdateFoodAnalysisItemsRequest {
  const list: UpdateFoodAnalysisItemsRequest["items"] = items
    .filter((i) => i.itemId !== options.removeItemId)
    .map((i) => {
      const edit = options.edit && options.edit.itemId === i.itemId ? options.edit : undefined;
      return {
        itemId: i.itemId,
        name: edit?.name ?? i.foodName,
        // Ad degisirse eski Ingilizce ad tasinmaz; sunucu yeni adla arar.
        englishName: edit?.englishName !== undefined ? edit.englishName : edit?.name != null ? null : i.englishName ?? null,
        preparationMethod: edit?.preparationMethod ?? i.preparationMethod,
        grams: grams[i.itemId] ?? i.grams,
        foodId: edit?.foodId ?? null,
      };
    });
  if (options.add) {
    list.push({ name: options.add.name, englishName: options.add.englishName ?? null, grams: options.add.grams });
  }
  return { items: list };
}

/** Analiz hatasini kullaniciya gosterilecek Turkce mesaja cevirir. Sunucunun mesajlari zaten Turkcedir. */
export function analysisErrorMessage(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 413) return "Fotoğraf çok büyük. Lütfen başka bir fotoğraf deneyin.";
    if (error.status === 401) return error.message;
    if (error.status >= 500 && error.status !== 503) return "Fotoğraf şu anda analiz edilemedi. Lütfen tekrar deneyin.";
    return error.message;
  }
  if (error instanceof NetworkError) {
    return "Sunucuya ulaşılamadı ya da analiz çok uzun sürdü. Bağlantınızı kontrol edip tekrar deneyin.";
  }
  return "Fotoğraf hazırlanamadı. Lütfen başka bir fotoğraf deneyin.";
}

/** Ayni fotografla tekrar denemek anlamli mi? (bozuk dosya / yemek yok gibi 400 hatalarinda degil) */
export function isRetryableAnalysisError(error: unknown): boolean {
  if (error instanceof ApiError) return error.status >= 500 || error.status === 408 || error.status === 429;
  return error instanceof NetworkError;
}

/** Fotograf ekraninda gosterilen bilgilendirme. Sunucunun dataNotice metni (saglayici adi iceriyor) gosterilmez. */
export const FOOD_PHOTO_NOTICE = "Değerler tahminidir, tıbbi beslenme tavsiyesi yerine geçmez.";

export function formatGrams(value: number): string {
  return value.toLocaleString("tr-TR", { maximumFractionDigits: 0 });
}

export function formatMacro(value: number): string {
  return value.toLocaleString("tr-TR", { maximumFractionDigits: 1 });
}
