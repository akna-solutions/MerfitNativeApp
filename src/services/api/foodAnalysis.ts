import { File } from "expo-file-system";
import { Platform } from "react-native";

import { apiRequest } from "./client";
import {
  ConfirmFoodAnalysisRequest,
  ConfirmFoodAnalysisResponse,
  FoodAnalysisHistoryItem,
  FoodAnalysisResult,
  FoodAnalysisStatus,
  PagedResult,
  UpdateFoodAnalysisItemsRequest,
} from "./types";

/**
 * Analiz yavas bir yapay zeka cagrisidir; sunucu kendi zaman asimini uygular (sira bekleme + saglayici).
 * Istemci sunucudan once vazgecmesin diye genel 15 sn yerine daha uzun bir sure kullanilir.
 */
export const FOOD_ANALYSIS_TIMEOUT_MS = 95_000;

/** Yuklenecek, cihazda hazirlanmis (kucultulmus, JPEG) fotograf. */
export type FoodPhotoUpload = { uri: string; mimeType: "image/jpeg"; fileName: string };

async function toFormData(photo: FoodPhotoUpload): Promise<FormData> {
  const form = new FormData();
  if (Platform.OS === "web") {
    // Web'de dosya nesnesi gerekir; yerel uri Blob'a cevrilir.
    const blob = await (await fetch(photo.uri)).blob();
    form.append("photo", blob, photo.fileName);
  } else {
    // SDK 57'de global fetch expo/fetch'tir; React Native'in { uri, name, type } dosya parcasini desteklemez
    // ("Unsupported FormDataPart implementation"). expo-file-system File'i Blob arayuzunu uygular, dosyayi okuyup gonderir.
    form.append("photo", new File(photo.uri), photo.fileName);
  }
  return form;
}

/** GET /api/food-analysis/status - ozellik acik mi, veri kullanimi bilgilendirmesi ve kalan gunluk hak. */
export async function getFoodAnalysisStatus(signal?: AbortSignal): Promise<FoodAnalysisStatus> {
  return apiRequest<FoodAnalysisStatus>("/api/food-analysis/status", { signal });
}

/** POST /api/food-analysis/analyze - fotograftaki yemekleri tahmin eder. Gunluge kayit YAPMAZ. */
export async function analyzeFoodPhoto(photo: FoodPhotoUpload, signal?: AbortSignal): Promise<FoodAnalysisResult> {
  return apiRequest<FoodAnalysisResult>("/api/food-analysis/analyze", {
    method: "POST",
    body: await toFormData(photo),
    signal,
    timeoutMs: FOOD_ANALYSIS_TIMEOUT_MS,
  });
}

/** GET /api/food-analysis/{id} - kullanicinin kendi analizi (onay bekleyen ya da kaydedilmis). */
export async function getFoodAnalysis(analysisId: number, signal?: AbortSignal): Promise<FoodAnalysisResult> {
  return apiRequest<FoodAnalysisResult>(`/api/food-analysis/${analysisId}`, { signal });
}

/**
 * PUT /api/food-analysis/{id}/items - kalemleri gunceller (ad, pisirme yontemi, gramaj, ekleme/silme, katalogdan secim).
 * Degisen kalemlerin besin degerleri sunucuda yeniden bulunur; yapay zeka cagrilmaz ve gunluge kayit yapilmaz.
 */
export async function updateFoodAnalysisItems(
  analysisId: number,
  request: UpdateFoodAnalysisItemsRequest,
  signal?: AbortSignal,
): Promise<FoodAnalysisResult> {
  return apiRequest<FoodAnalysisResult>(`/api/food-analysis/${analysisId}/items`, {
    method: "PUT",
    body: request,
    signal,
    // Yeni ad dis besin veri tabanlarinda aranabilir; genel 15 sn yetmeyebilir.
    timeoutMs: 30_000,
  });
}

/** GET /api/food-analysis/history - son fotograf analizleri. */
export async function getFoodAnalysisHistory(page = 1, pageSize = 20): Promise<PagedResult<FoodAnalysisHistoryItem>> {
  return apiRequest<PagedResult<FoodAnalysisHistoryItem>>("/api/food-analysis/history", { query: { page, pageSize } });
}

/** POST /api/food-analysis/{id}/confirm - kullanicinin onayladigi porsiyonlari gunluge ekler. */
export async function confirmFoodAnalysis(
  analysisId: number,
  request: ConfirmFoodAnalysisRequest,
): Promise<ConfirmFoodAnalysisResponse> {
  return apiRequest<ConfirmFoodAnalysisResponse>(`/api/food-analysis/${analysisId}/confirm`, {
    method: "POST",
    body: request,
  });
}
