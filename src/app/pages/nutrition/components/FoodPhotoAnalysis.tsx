import { Ionicons } from "@expo/vector-icons";
import { useEffect, useRef, useState } from "react";
import { Image, Linking, Pressable, ScrollView, StyleSheet, Text, TextInput, View } from "react-native";
import { DumbbellSpinner } from "../../../../shared/motion/DumbbellSpinner";

import { ApiError } from "../../../../services/api/client";
import {
  analyzeFoodPhoto,
  confirmFoodAnalysis,
  FoodPhotoUpload,
  getFoodAnalysisStatus,
  updateFoodAnalysisItems,
} from "../../../../services/api/foodAnalysis";
import { searchFoods } from "../../../../services/api/foods";
import {
  ApiMealType,
  FoodAnalysisItem,
  FoodAnalysisResult,
  FoodAnalysisStatus,
  FoodListItem,
} from "../../../../services/api/types";
import { useTheme } from "../../../../shared/theme/ThemeContext";
import {
  analysisErrorMessage,
  buildUpdateRequest,
  computeTotals,
  CONFIDENCE_LABELS,
  formatGrams,
  FOOD_PHOTO_NOTICE,
  formatMacro,
  isRetryableAnalysisError,
  ItemEdit,
  MAX_GRAMS,
  MEAL_TYPE_OPTIONS,
  MIN_GRAMS,
  NUTRITION_SOURCE_LABELS,
  nutrientsFor,
  parseGrams,
  PhotoSource,
  pickFoodPhoto,
  PREPARATION_OPTIONS,
  prepareFoodPhoto,
} from "../foodPhoto";
import { MealEntry } from "../types";
import { CapturedPhoto, FoodPhotoCamera } from "./FoodPhotoCamera";

type Phase = "choose" | "camera" | "preview" | "analyzing" | "error" | "result";

type Props = {
  /** Varsayilan ogun; kullanici sonuc ekraninda degistirebilir. */
  mealType: ApiMealType;
  /** "yyyy-MM-dd" */
  date: string;
  /** Onaydan sonra gunluge eklenen kayitlar. */
  onLogged: (entries: MealEntry[]) => void;
  /** Verilmezse "Geri" baglantisi gosterilmez; pencere kapat ya da asagi cekme ile kapanir. */
  onBack?: () => void;
};

/**
 * Fotograftan ogun ekleme: kamera/galeri -> onizleme (yeniden cek / analiz et) -> kucultme + JPEG -> sunucuda analiz
 * -> kullanici yemekleri duzenler (ad, gramaj, pisirme yontemi, ekle/sil, katalogdan sec) ve ogunu secer -> onaylayinca
 * gunluge yazilir. Besin degerleri sunucudaki veri kaynaklarindan gelir; "Öğüne kaydet"e basilmadan kayit yapilmaz.
 */
export function FoodPhotoAnalysis({ mealType: initialMealType, date, onLogged, onBack }: Props) {
  const { colors, isDark } = useTheme();
  const [phase, setPhase] = useState<Phase>("choose");
  const [status, setStatus] = useState<FoodAnalysisStatus | null>(null);
  const [denied, setDenied] = useState<{ source: PhotoSource; canAskAgain: boolean } | null>(null);
  const [captured, setCaptured] = useState<{ photo: CapturedPhoto; source: PhotoSource } | null>(null);
  const [photo, setPhoto] = useState<FoodPhotoUpload | null>(null);
  const [error, setError] = useState<{ message: string; retryable: boolean } | null>(null);
  const [result, setResult] = useState<FoodAnalysisResult | null>(null);
  const [gramsText, setGramsText] = useState<Record<number, string>>({});
  const [mealType, setMealType] = useState<ApiMealType>(initialMealType);
  const [isUpdating, setIsUpdating] = useState(false);
  const [updateError, setUpdateError] = useState<string | null>(null);
  const [isSaving, setIsSaving] = useState(false);
  const [saveError, setSaveError] = useState<string | null>(null);
  const [isAdding, setIsAdding] = useState(false);
  const analysisRef = useRef<AbortController | null>(null);
  const savedRef = useRef(false);

  // Kalan hak ve veri kullanimi bilgisi; sunucuya ulasilamazsa varsayilan bilgilendirme gosterilir.
  useEffect(() => {
    const controller = new AbortController();
    getFoodAnalysisStatus(controller.signal)
      .then(setStatus)
      .catch(() => undefined);
    return () => controller.abort();
  }, []);

  // Ekran kapanirsa suren analiz iptal edilir.
  useEffect(() => () => analysisRef.current?.abort(), []);

  /** Sunucudan gelen sonucu ekrana alir; gramaj kutulari sunucunun guncel gramajiyla doldurulur. */
  const applyResult = (analysis: FoodAnalysisResult) => {
    setResult(analysis);
    // Duz sayi: yerel binlik ayirici ("1.200") ondalik olarak okunmasin.
    setGramsText(Object.fromEntries(analysis.items.map((i) => [i.itemId, String(Math.round(i.grams ?? i.estimatedGrams))])));
  };

  const runAnalysis = async (upload: FoodPhotoUpload) => {
    const controller = new AbortController();
    analysisRef.current = controller;
    setPhase("analyzing");
    setError(null);
    try {
      const analysis = await analyzeFoodPhoto(upload, controller.signal);
      if (controller.signal.aborted) return;
      applyResult(analysis);
      setStatus((prev) => (prev ? { ...prev, remainingAnalyses: analysis.remainingAnalyses } : prev));
      setPhase("result");
    } catch (e) {
      if (controller.signal.aborted) return;
      setError({ message: analysisErrorMessage(e), retryable: isRetryableAnalysisError(e) });
      setPhase("error");
    } finally {
      if (analysisRef.current === controller) analysisRef.current = null;
    }
  };

  const handlePick = async (source: PhotoSource) => {
    setDenied(null);
    setError(null);
    try {
      const picked = await pickFoodPhoto(source);
      if (picked.status === "denied") {
        setDenied({ source: picked.source, canAskAgain: picked.canAskAgain });
        return;
      }
      if (picked.status === "canceled") return;
      showPreview(picked, source);
    } catch (e) {
      setError({ message: analysisErrorMessage(e), retryable: false });
      setPhase("error");
    }
  };

  /** Cekilen ya da secilen fotograf once onizlenir; kullanici "Analiz et"e basmadan yukleme yapilmaz. */
  const showPreview = (picked: CapturedPhoto, source: PhotoSource) => {
    setCaptured({ photo: { uri: picked.uri, width: picked.width, height: picked.height }, source });
    setPhase("preview");
  };

  /** Onizlenen fotografi kucultup analize gonderir. */
  const analyzeCaptured = async () => {
    if (!captured) return;
    setPhase("analyzing");
    try {
      const upload = await prepareFoodPhoto(captured.photo);
      setPhoto(upload);
      await runAnalysis(upload);
    } catch (e) {
      setError({ message: analysisErrorMessage(e), retryable: false });
      setPhase("error");
    }
  };

  const retake = () => {
    const source = captured?.source ?? "camera";
    setCaptured(null);
    if (source === "camera") {
      setPhase("camera");
    } else {
      setPhase("choose");
      void handlePick("library");
    }
  };

  const handleCancelAnalysis = () => {
    analysisRef.current?.abort();
    analysisRef.current = null;
    setPhase("choose");
  };

  const startOver = () => {
    setResult(null);
    setPhoto(null);
    setCaptured(null);
    setError(null);
    setSaveError(null);
    setUpdateError(null);
    setIsAdding(false);
    setPhase("choose");
  };

  const items = result?.items ?? [];
  const grams = Object.fromEntries(items.map((i) => [i.itemId, parseGrams(gramsText[i.itemId] ?? "")]));
  const totals = computeTotals(items, grams);
  const hasInvalidGrams = items.some((i) => grams[i.itemId] == null);
  const missingNutrition = items.filter((i) => !i.per100g || i.nutritionSource === "none");
  const isConfirmed = result?.status === "confirmed";
  const lowConfidence = items.some((i) => i.confidenceLevel === "low" || i.portionUncertainty === "high");
  const hiddenFat = items.some((i) => i.mayContainHiddenFat);
  // Porsiyon zorunlu onaylatilmaz (kullanici istegi); dusuk guvende yalnizca uyarilir.
  const canSave =
    items.length > 0 && !hasInvalidGrams && missingNutrition.length === 0 && !isSaving && !isUpdating && !isConfirmed;

  /** Kalem listesini sunucuda gunceller; besin degerleri sunucuda yeniden bulunur. */
  const sendUpdate = async (options: Parameters<typeof buildUpdateRequest>[2]) => {
    if (!result || isUpdating) return false;
    setIsUpdating(true);
    setUpdateError(null);
    try {
      const updated = await updateFoodAnalysisItems(result.analysisId, buildUpdateRequest(items, grams, options));
      applyResult(updated);
      return true;
    } catch (e) {
      setUpdateError(e instanceof ApiError ? e.message : "Değişiklik kaydedilemedi. Lütfen tekrar deneyin.");
      return false;
    } finally {
      setIsUpdating(false);
    }
  };

  const handleEdit = (edit: ItemEdit) => sendUpdate({ edit });
  const handleRemove = (itemId: number) => sendUpdate({ removeItemId: itemId });
  const handleAdd = async (add: { name: string; grams: number; englishName?: string | null }) => {
    const ok = await sendUpdate({ add });
    if (ok) setIsAdding(false);
    return ok;
  };

  const handleSave = async () => {
    if (!result || !canSave || savedRef.current) return;
    setIsSaving(true);
    setSaveError(null);
    try {
      const response = await confirmFoodAnalysis(result.analysisId, {
        date,
        mealType,
        items: items.map((i) => ({ itemId: i.itemId, grams: grams[i.itemId] as number })),
      });
      savedRef.current = true;
      onLogged(response.entries.map((e) => ({ id: String(e.id), type: e.type, name: e.name, calories: e.calories })));
    } catch (e) {
      setSaveError(e instanceof ApiError ? e.message : "Öğün kaydedilemedi. Lütfen tekrar deneyin.");
    } finally {
      setIsSaving(false);
    }
  };

  const disabled = status?.enabled === false;
  const outOfQuota = status != null && status.remainingAnalyses <= 0;

  // Sonuc ekraninda "Yeni fotoğraf" her zaman gosterilir; "Geri" yalnizca onBack verildiyse.
  const backAction = phase === "result" ? startOver : onBack;
  const backRow = backAction ? (
    <Pressable onPress={backAction} hitSlop={8} style={styles.backRow}>
      <Ionicons name="chevron-back" size={16} color={colors.primary} />
      <Text style={[styles.backLabel, { color: colors.primary }]}>{phase === "result" ? "Yeni fotoğraf" : "Geri"}</Text>
    </Pressable>
  ) : null;

  if (phase === "camera") {
    return <FoodPhotoCamera onCaptured={(p) => showPreview(p, "camera")} onCancel={() => setPhase("choose")} />;
  }

  if (phase === "preview" && captured) {
    return (
      <View style={styles.container} testID="food-photo-preview">
        <Text style={[styles.title, { color: colors.text }]}>Fotoğrafı kontrol et</Text>
        <Text style={[styles.subtitle, { color: colors.textSecondary }]}>
          Tabağın tamamı net görünüyor mu? Bulanık ya da karanlık fotoğrafta tahminler zayıflar.
        </Text>
        <Image
          source={{ uri: captured.photo.uri }}
          style={[styles.preview, { backgroundColor: colors.card, aspectRatio: captured.photo.width / Math.max(captured.photo.height, 1) }]}
          resizeMode="cover"
          accessibilityLabel="Seçilen yemek fotoğrafı"
        />
        <View style={styles.previewRow}>
          <Pressable
            onPress={retake}
            testID="food-photo-retake"
            accessibilityRole="button"
            style={[styles.secondaryButton, { borderColor: colors.primary }]}
          >
            <Text style={[styles.secondaryLabel, { color: colors.primary }]}>
              {captured.source === "camera" ? "Yeniden çek" : "Başka seç"}
            </Text>
          </Pressable>
          <Pressable
            onPress={analyzeCaptured}
            testID="food-photo-analyze"
            accessibilityRole="button"
            style={[styles.primaryButton, styles.flex, { backgroundColor: colors.primary }]}
          >
            <Text style={styles.primaryLabel}>Analiz et</Text>
          </Pressable>
        </View>
      </View>
    );
  }

  if (phase === "analyzing") {
    return (
      <View style={styles.centerBox} testID="food-photo-analyzing">
        <DumbbellSpinner color={colors.primary} size="large" />
        <Text style={[styles.centerTitle, { color: colors.text }]}>Fotoğraf analiz ediliyor...</Text>
        <Text style={[styles.centerText, { color: colors.textSecondary }]}>Bu işlem birkaç saniye sürebilir.</Text>
        <Pressable onPress={handleCancelAnalysis} hitSlop={8}>
          <Text style={[styles.linkLabel, { color: colors.textSecondary }]}>Vazgeç</Text>
        </Pressable>
      </View>
    );
  }

  if (phase === "error" && error) {
    return (
      <View style={styles.container}>
        {backRow}
        <View style={styles.centerBox} testID="food-photo-error">
          <Ionicons name="alert-circle-outline" size={32} color={colors.danger} />
          <Text style={[styles.centerText, { color: colors.text }]}>{error.message}</Text>
          {error.retryable && photo ? (
            <Pressable onPress={() => runAnalysis(photo)} style={[styles.primaryButton, { backgroundColor: colors.primary }]}>
              <Text style={styles.primaryLabel}>Tekrar dene</Text>
            </Pressable>
          ) : null}
          <Pressable onPress={startOver} hitSlop={8}>
            <Text style={[styles.linkLabel, { color: colors.primary }]}>Başka fotoğraf seç</Text>
          </Pressable>
        </View>
      </View>
    );
  }

  if (phase === "result" && result) {
    const notes: string[] = [];
    if (result.imageQuality === "blurry" || result.imageQuality === "dark" || result.imageQuality === "partial") {
      notes.push("Fotoğraf net değil ya da tabağın bir kısmı görünmüyor; yemekleri ve gramajları kontrol et.");
    }
    if (lowConfidence) notes.push("Bazı gramajlar fotoğraftan güvenle tahmin edilemedi. Lütfen gramajları kontrol et.");
    if (hiddenFat) notes.push("Görünmeyen yağ, sos ya da tereyağı kesin olarak bilinemez; gerçek değerler daha yüksek olabilir.");
    if (result.unidentifiedItems.length > 0) {
      notes.push(`Tanımlanamayanlar: ${result.unidentifiedItems.join(", ")}. İstersen aşağıdan yiyecek olarak ekleyebilirsin.`);
    }

    return (
      <ScrollView contentContainerStyle={styles.container} keyboardShouldPersistTaps="handled" showsVerticalScrollIndicator={false}>
        {backRow}
        <Text style={[styles.title, { color: colors.text }]}>{result.foodName}</Text>
        <Text style={[styles.subtitle, { color: colors.textSecondary }]}>
          Yemekler ve gramajlar fotoğraftan tahmin edildi; besin değerleri besin veri tabanlarından hesaplandı. Kaydetmeden önce
          düzenleyebilirsin. {CONFIDENCE_LABELS[result.confidenceLevel] ?? ""}.
        </Text>

        {result.reused ? (
          <Text style={[styles.hint, { color: colors.textSecondary }]} testID="food-photo-reused">
            Bu fotoğraf daha önce analiz edildi; analiz hakkın düşmedi.
          </Text>
        ) : null}

        {isConfirmed ? (
          <View style={[styles.warningBox, { backgroundColor: colors.card, borderColor: colors.border }]} testID="food-photo-confirmed">
            <Text style={[styles.warningText, { color: colors.text }]}>Bu analiz zaten öğüne kaydedildi.</Text>
          </View>
        ) : null}

        {result.clarificationQuestion ? (
          <View style={[styles.warningBox, { backgroundColor: colors.card, borderColor: colors.primary }]} testID="food-photo-question">
            <Text style={[styles.warningText, { color: colors.text, fontWeight: "700" }]}>{result.clarificationQuestion}</Text>
            <Text style={[styles.warningText, { color: colors.textSecondary }]}>Yemeğin adını ya da pişirme yöntemini aşağıdan düzeltebilirsin.</Text>
          </View>
        ) : null}

        {notes.length > 0 ? (
          <View style={[styles.warningBox, { backgroundColor: colors.card, borderColor: colors.border }]} testID="food-photo-warnings">
            {notes.map((n) => (
              <Text key={n} style={[styles.warningText, { color: colors.text }]}>• {n}</Text>
            ))}
          </View>
        ) : null}

        {items.map((item) => (
          <ItemRow
            key={item.itemId}
            item={item}
            text={gramsText[item.itemId] ?? ""}
            grams={grams[item.itemId]}
            isDark={isDark}
            locked={isUpdating || isConfirmed}
            onChangeText={(t) => setGramsText((prev) => ({ ...prev, [item.itemId]: t }))}
            onEdit={handleEdit}
            onRemove={() => handleRemove(item.itemId)}
          />
        ))}

        {items.length === 0 ? (
          <Text style={[styles.hint, { color: colors.textSecondary }]}>Listede yiyecek kalmadı. Aşağıdan ekleyebilirsin.</Text>
        ) : null}

        {!isConfirmed ? (
          isAdding ? (
            <AddItemForm isDark={isDark} busy={isUpdating} onCancel={() => setIsAdding(false)} onSubmit={handleAdd} />
          ) : items.length < 15 ? (
            <Pressable onPress={() => setIsAdding(true)} hitSlop={8} style={styles.addRow} testID="food-photo-add" accessibilityRole="button">
              <Ionicons name="add-circle-outline" size={18} color={colors.primary} />
              <Text style={[styles.linkLabel, { color: colors.primary, marginTop: 0 }]}>Yiyecek ekle</Text>
            </Pressable>
          ) : null
        ) : null}

        {isUpdating ? <Text style={[styles.hint, { color: colors.textSecondary }]}>Besin değerleri güncelleniyor...</Text> : null}
        {updateError ? <Text style={[styles.hint, { color: colors.danger }]}>{updateError}</Text> : null}

        <View style={[styles.totalsCard, { backgroundColor: colors.card, borderColor: colors.border }]} testID="food-photo-totals">
          <Text style={[styles.totalsLabel, { color: colors.textSecondary }]}>Toplam (tahmini) · {formatGrams(totals.grams)} g</Text>
          <Text style={[styles.totalsCalories, { color: colors.text }]}>{Math.round(totals.calories)} kcal</Text>
          <Text style={[styles.macroText, { color: colors.textSecondary }]}>
            Protein {formatMacro(totals.protein)} g · Karb. {formatMacro(totals.carbs)} g · Yağ {formatMacro(totals.fat)} g
          </Text>
        </View>

        <Text style={[styles.sectionLabel, { color: colors.textSecondary }]}>Öğün</Text>
        <View style={styles.chipRow} accessibilityRole="radiogroup">
          {MEAL_TYPE_OPTIONS.map((o) => {
            const active = o.value === mealType;
            return (
              <Pressable
                key={o.value}
                onPress={() => setMealType(o.value)}
                disabled={isConfirmed}
                accessibilityRole="radio"
                accessibilityState={{ selected: active }}
                testID={`food-photo-meal-${o.value}`}
                style={[styles.chip, { borderColor: active ? colors.primary : colors.border, backgroundColor: active ? colors.primary : "transparent" }]}
              >
                <Text style={[styles.chipLabel, { color: active ? "#FFFFFF" : colors.text }]}>{o.label}</Text>
              </Pressable>
            );
          })}
        </View>

        {missingNutrition.length > 0 && !isConfirmed ? (
          <Text style={[styles.hint, { color: colors.danger }]} testID="food-photo-missing">
            Besin değeri bulunamayan yiyecekler var. Katalogdan seç, adını düzelt ya da listeden sil.
          </Text>
        ) : null}
        {saveError ? <Text style={[styles.hint, { color: colors.danger }]}>{saveError}</Text> : null}

        <Pressable
          disabled={!canSave}
          onPress={handleSave}
          testID="food-photo-save"
          accessibilityRole="button"
          accessibilityState={{ disabled: !canSave }}
          style={[styles.primaryButton, styles.saveButton, { backgroundColor: colors.primary, opacity: canSave ? 1 : 0.5 }]}
        >
          {isSaving ? (
            <DumbbellSpinner color="#FFFFFF" />
          ) : (
            <Text style={styles.primaryLabel}>Öğüne kaydet · {Math.round(totals.calories)} kcal</Text>
          )}
        </Pressable>
        <Text style={[styles.noticeText, styles.footerNotice, { color: colors.textSecondary }]}>{FOOD_PHOTO_NOTICE}</Text>
      </ScrollView>
    );
  }

  return (
    <View style={styles.container}>
      {backRow}
      <Text style={[styles.title, { color: colors.text }]}>Fotoğrafla ekle</Text>
      <Text style={[styles.subtitle, { color: colors.textSecondary }]}>
        Tabağın tamamı görünecek şekilde, yukarıdan ve iyi ışıkta çek. Sonuçları kaydetmeden önce düzenleyebilirsin.
      </Text>

      {denied ? (
        <View style={[styles.warningBox, { backgroundColor: colors.dangerBackground, borderColor: colors.dangerBorder }]} testID="food-photo-denied">
          <Text style={[styles.warningText, { color: colors.text }]}>
            {denied.source === "camera"
              ? "Fotoğraf çekmek için kamera izni gerekiyor."
              : "Galeriden fotoğraf seçmek için fotoğraflara erişim izni gerekiyor."}
          </Text>
          {!denied.canAskAgain ? (
            <Pressable onPress={() => Linking.openSettings()} hitSlop={8}>
              <Text style={[styles.linkLabel, { color: colors.primary }]}>Ayarları aç</Text>
            </Pressable>
          ) : null}
        </View>
      ) : null}

      {disabled ? (
        <Text style={[styles.hint, { color: colors.textSecondary }]}>Fotoğraf analizi şu anda kullanılamıyor. Öğünü listeden arayarak ekleyebilirsin.</Text>
      ) : outOfQuota ? (
        <Text style={[styles.hint, { color: colors.textSecondary }]}>Bugünlük fotoğraf analizi hakkın doldu. Öğünü listeden arayarak ekleyebilirsin.</Text>
      ) : (
        <View style={styles.sourceRow}>
          <SourceButton icon="camera-outline" label="Fotoğraf çek" onPress={() => {
              setDenied(null);
              setPhase("camera");
            }} testID="food-photo-camera" />
          <SourceButton icon="images-outline" label="Galeriden seç" onPress={() => handlePick("library")} testID="food-photo-library" />
        </View>
      )}

      {status && !disabled ? (
        <Text style={[styles.quota, { color: colors.textSecondary }]}>
          Bugün kalan analiz hakkın: {status.remainingAnalyses}/{status.dailyLimit}
        </Text>
      ) : null}

      <View style={[styles.noticeBox, { backgroundColor: colors.card, borderColor: colors.border }]}>
        <Ionicons name="information-circle-outline" size={16} color={colors.textSecondary} />
        <Text style={[styles.noticeText, { color: colors.textSecondary }]} testID="food-photo-notice">{FOOD_PHOTO_NOTICE}</Text>
      </View>
    </View>
  );
}

function SourceButton({ icon, label, onPress, testID }: { icon: "camera-outline" | "images-outline"; label: string; onPress: () => void; testID: string }) {
  const { colors } = useTheme();
  return (
    <Pressable
      onPress={onPress}
      testID={testID}
      accessibilityRole="button"
      style={[styles.sourceButton, { backgroundColor: colors.card, borderColor: colors.primary }]}
    >
      <Ionicons name={icon} size={26} color={colors.primary} />
      <Text style={[styles.sourceLabel, { color: colors.text }]}>{label}</Text>
    </Pressable>
  );
}

type ItemRowProps = {
  item: FoodAnalysisItem;
  text: string;
  grams: number | null;
  isDark: boolean;
  /** Guncelleme surerken ya da analiz kaydedildiyse duzenleme kapali. */
  locked: boolean;
  onChangeText: (text: string) => void;
  onEdit: (edit: ItemEdit) => Promise<boolean>;
  onRemove: () => void;
};

function ItemRow({ item, text, grams, isDark, locked, onChangeText, onEdit, onRemove }: ItemRowProps) {
  const { colors } = useTheme();
  const [mode, setMode] = useState<"view" | "rename" | "search">("view");
  const [nameText, setNameText] = useState(item.foodName);
  const values = grams != null && item.per100g ? nutrientsFor(item.per100g, grams) : null;
  const hasNutrition = !!item.per100g && item.nutritionSource !== "none";
  const needsCheck = item.confidenceLevel === "low" || item.portionUncertainty === "high";

  const submitRename = async () => {
    const name = nameText.trim();
    if (name.length < 2 || name === item.foodName) {
      setMode("view");
      return;
    }
    if (await onEdit({ itemId: item.itemId, name })) setMode("view");
  };

  return (
    <View
      testID={`food-photo-item-${item.itemId}`}
      style={[styles.itemCard, { backgroundColor: colors.card, borderColor: hasNutrition ? colors.border : colors.danger }]}
    >
      <View style={styles.itemHeader}>
        <View style={styles.flex}>
          {mode === "rename" ? (
            <View style={styles.renameRow}>
              <TextInput
                value={nameText}
                onChangeText={setNameText}
                autoFocus
                maxLength={80}
                keyboardAppearance={isDark ? "dark" : "light"}
                onSubmitEditing={submitRename}
                style={[styles.renameInput, { color: colors.text, borderColor: colors.border, backgroundColor: colors.inputBackground }]}
                accessibilityLabel="Yiyecek adı"
                testID={`food-photo-name-input-${item.itemId}`}
              />
              <Pressable onPress={submitRename} disabled={locked} hitSlop={8} testID={`food-photo-name-save-${item.itemId}`} accessibilityRole="button" accessibilityLabel="Adı kaydet">
                <Ionicons name="checkmark" size={22} color={colors.primary} />
              </Pressable>
            </View>
          ) : (
            <Pressable
              onPress={() => {
                setNameText(item.foodName);
                setMode("rename");
              }}
              disabled={locked}
              accessibilityRole="button"
              accessibilityLabel={`${item.foodName} adını düzenle`}
              testID={`food-photo-rename-${item.itemId}`}
              style={styles.nameRow}
            >
              <Text style={[styles.itemName, { color: colors.text }]}>{item.foodName}</Text>
              <Ionicons name="pencil" size={13} color={colors.textSecondary} />
            </Pressable>
          )}
          <Text style={[styles.itemMeta, { color: colors.textSecondary }]} testID={`food-photo-source-${item.itemId}`}>
            {NUTRITION_SOURCE_LABELS[item.nutritionSource] ?? NUTRITION_SOURCE_LABELS.none}
            {item.matchedFoodName && hasNutrition ? ` · ${item.matchedFoodName}` : ""}
          </Text>
          <Text style={[styles.itemMeta, { color: colors.textSecondary }]}>
            {CONFIDENCE_LABELS[item.confidenceLevel] ?? CONFIDENCE_LABELS.medium} · tahmini {formatGrams(item.minGrams)}–{formatGrams(item.maxGrams)} g
          </Text>
        </View>
        <Pressable
          onPress={onRemove}
          disabled={locked}
          hitSlop={8}
          accessibilityRole="button"
          accessibilityLabel={`${item.foodName} sil`}
          testID={`food-photo-remove-${item.itemId}`}
        >
          <Ionicons name="trash-outline" size={20} color={colors.textSecondary} />
        </Pressable>
      </View>

      <View style={styles.chipRow}>
        {PREPARATION_OPTIONS.map((o) => {
          const active = o.value === item.preparationMethod;
          return (
            <Pressable
              key={o.value}
              disabled={locked || active}
              onPress={() => onEdit({ itemId: item.itemId, preparationMethod: o.value })}
              accessibilityRole="radio"
              accessibilityState={{ selected: active }}
              testID={`food-photo-prep-${item.itemId}-${o.value}`}
              style={[styles.smallChip, { borderColor: active ? colors.primary : colors.border, backgroundColor: active ? colors.primary : "transparent" }]}
            >
              <Text style={[styles.smallChipLabel, { color: active ? "#FFFFFF" : colors.textSecondary }]}>{o.label}</Text>
            </Pressable>
          );
        })}
      </View>

      <View style={styles.gramsRow}>
        <View style={[styles.inputWrapper, { borderColor: grams == null ? colors.danger : colors.border, backgroundColor: colors.inputBackground }]}>
          <TextInput
            value={text}
            onChangeText={onChangeText}
            editable={!locked}
            keyboardType="decimal-pad"
            keyboardAppearance={isDark ? "dark" : "light"}
            selectTextOnFocus
            style={[styles.input, { color: colors.text }]}
            accessibilityLabel={`${item.foodName} gram`}
            testID={`food-photo-grams-${item.itemId}`}
          />
          <Text style={[styles.inputUnit, { color: colors.textSecondary }]}>g</Text>
        </View>
        <View style={styles.itemValues}>
          <Text style={[styles.itemCalories, { color: colors.text }]} testID={`food-photo-kcal-${item.itemId}`}>
            {values ? `${Math.round(values.calories)} kcal` : "-"}
          </Text>
          {values ? (
            <Text style={[styles.itemMeta, { color: colors.textSecondary }]}>
              P {formatMacro(values.protein)} · K {formatMacro(values.carbs)} · Y {formatMacro(values.fat)} g
            </Text>
          ) : null}
        </View>
      </View>
      {grams == null ? (
        <Text style={[styles.hint, { color: colors.danger }]}>{MIN_GRAMS} ile {MAX_GRAMS} g arasında bir değer gir.</Text>
      ) : needsCheck ? (
        <Text style={[styles.hint, { color: colors.textSecondary }]} testID={`food-photo-check-${item.itemId}`}>
          Gramaj fotoğraftan güvenle tahmin edilemedi; mümkünse kontrol et.
        </Text>
      ) : null}
      {item.uncertainty ? <Text style={[styles.itemMeta, { color: colors.textSecondary }]}>{item.uncertainty}</Text> : null}

      {!hasNutrition ? (
        mode === "search" ? (
          <FoodSearch
            initialQuery={item.foodName}
            isDark={isDark}
            onCancel={() => setMode("view")}
            onSelect={async (food) => {
              if (await onEdit({ itemId: item.itemId, foodId: food.id })) setMode("view");
            }}
          />
        ) : (
          <Pressable onPress={() => setMode("search")} disabled={locked} hitSlop={8} testID={`food-photo-select-${item.itemId}`} accessibilityRole="button">
            <Text style={[styles.linkLabel, { color: colors.primary }]}>Besin değeri bulunamadı · Katalogdan seç</Text>
          </Pressable>
        )
      ) : null}
    </View>
  );
}

/** Besin katalogunda arama; secilen besinin 100 g degerleri sunucuda kaleme yazilir. */
function FoodSearch({
  initialQuery,
  isDark,
  onSelect,
  onCancel,
}: {
  initialQuery: string;
  isDark: boolean;
  onSelect: (food: FoodListItem) => void;
  onCancel: () => void;
}) {
  const { colors } = useTheme();
  const [query, setQuery] = useState(initialQuery);
  const [foods, setFoods] = useState<FoodListItem[]>([]);
  const [isSearching, setIsSearching] = useState(false);
  const [searchError, setSearchError] = useState<string | null>(null);

  useEffect(() => {
    const term = query.trim();
    if (term.length < 2) {
      setFoods([]);
      return;
    }
    let active = true;
    const timer = setTimeout(() => {
      setIsSearching(true);
      setSearchError(null);
      searchFoods({ search: term, pageSize: 8 })
        .then((r) => active && setFoods(r.items))
        .catch(() => active && setSearchError("Arama yapılamadı."))
        .finally(() => active && setIsSearching(false));
    }, 300);
    return () => {
      active = false;
      clearTimeout(timer);
    };
  }, [query]);

  return (
    <View style={styles.searchBox}>
      <TextInput
        value={query}
        onChangeText={setQuery}
        placeholder="Besin ara"
        placeholderTextColor={colors.textSecondary}
        keyboardAppearance={isDark ? "dark" : "light"}
        style={[styles.renameInput, { color: colors.text, borderColor: colors.border, backgroundColor: colors.inputBackground }]}
        testID="food-photo-search-input"
      />
      {isSearching ? <Text style={[styles.itemMeta, { color: colors.textSecondary }]}>Aranıyor...</Text> : null}
      {searchError ? <Text style={[styles.hint, { color: colors.danger }]}>{searchError}</Text> : null}
      {foods.map((f) => (
        <Pressable key={f.id} onPress={() => onSelect(f)} style={[styles.searchItem, { borderColor: colors.border }]} testID={`food-photo-search-${f.id}`}>
          <Text style={[styles.searchName, { color: colors.text }]}>{f.name}</Text>
          <Text style={[styles.itemMeta, { color: colors.textSecondary }]}>
            {f.brand ? `${f.brand} · ` : ""}
            {Math.round(f.calories)} kcal / {formatGrams(f.servingSize)} {f.servingUnit}
          </Text>
        </Pressable>
      ))}
      <Pressable onPress={onCancel} hitSlop={8}>
        <Text style={[styles.linkLabel, { color: colors.textSecondary }]}>Vazgeç</Text>
      </Pressable>
    </View>
  );
}

/** Fotografta gorunmeyen ya da tanimlanamayan yiyecegi ekler; besin degeri sunucuda bulunur. */
function AddItemForm({
  isDark,
  busy,
  onSubmit,
  onCancel,
}: {
  isDark: boolean;
  busy: boolean;
  onSubmit: (add: { name: string; grams: number; englishName?: string | null }) => Promise<boolean>;
  onCancel: () => void;
}) {
  const { colors } = useTheme();
  const [name, setName] = useState("");
  const [gramsText, setGramsText] = useState("");
  const grams = parseGrams(gramsText);
  const valid = name.trim().length >= 2 && grams != null && !busy;

  return (
    <View style={[styles.itemCard, { backgroundColor: colors.card, borderColor: colors.primary }]} testID="food-photo-add-form">
      <Text style={[styles.itemName, { color: colors.text }]}>Yiyecek ekle</Text>
      <TextInput
        value={name}
        onChangeText={setName}
        placeholder="Yiyecek adı (ör. Ayran)"
        placeholderTextColor={colors.textSecondary}
        maxLength={80}
        keyboardAppearance={isDark ? "dark" : "light"}
        style={[styles.renameInput, styles.formInput, { color: colors.text, borderColor: colors.border, backgroundColor: colors.inputBackground }]}
        testID="food-photo-add-name"
      />
      <TextInput
        value={gramsText}
        onChangeText={setGramsText}
        placeholder="Gram"
        placeholderTextColor={colors.textSecondary}
        keyboardType="decimal-pad"
        keyboardAppearance={isDark ? "dark" : "light"}
        style={[styles.renameInput, styles.formInput, { color: colors.text, borderColor: colors.border, backgroundColor: colors.inputBackground }]}
        testID="food-photo-add-grams"
      />
      <View style={styles.previewRow}>
        <Pressable onPress={onCancel} style={[styles.secondaryButton, { borderColor: colors.border }]} accessibilityRole="button">
          <Text style={[styles.secondaryLabel, { color: colors.textSecondary }]}>Vazgeç</Text>
        </Pressable>
        <Pressable
          onPress={() => valid && onSubmit({ name: name.trim(), grams: grams as number })}
          disabled={!valid}
          testID="food-photo-add-submit"
          accessibilityRole="button"
          style={[styles.primaryButton, styles.flex, { backgroundColor: colors.primary, opacity: valid ? 1 : 0.5 }]}
        >
          <Text style={styles.primaryLabel}>Ekle</Text>
        </Pressable>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  flex: { flex: 1 },
  container: { paddingTop: 12, paddingBottom: 24 },
  backRow: { flexDirection: "row", alignItems: "center", gap: 2, alignSelf: "flex-start" },
  backLabel: { fontSize: 13, fontWeight: "600" },
  title: { fontSize: 17, fontWeight: "700", marginTop: 12 },
  subtitle: { fontSize: 12, marginTop: 4, lineHeight: 17 },
  sourceRow: { flexDirection: "row", gap: 12, marginTop: 18 },
  sourceButton: {
    flex: 1,
    height: 92,
    borderRadius: 16,
    borderWidth: 1,
    alignItems: "center",
    justifyContent: "center",
    gap: 8,
  },
  sourceLabel: { fontSize: 13, fontWeight: "700" },
  quota: { fontSize: 12, fontWeight: "600", marginTop: 12 },
  noticeBox: {
    flexDirection: "row",
    gap: 8,
    borderRadius: 14,
    borderWidth: StyleSheet.hairlineWidth,
    padding: 12,
    marginTop: 16,
  },
  noticeText: { flex: 1, fontSize: 11, lineHeight: 16 },
  warningBox: { borderRadius: 14, borderWidth: 1, padding: 12, marginTop: 14, gap: 6 },
  warningText: { fontSize: 12, lineHeight: 17 },
  centerBox: { alignItems: "center", gap: 12, paddingVertical: 36, paddingHorizontal: 12 },
  centerTitle: { fontSize: 15, fontWeight: "700" },
  centerText: { fontSize: 13, textAlign: "center", lineHeight: 19 },
  linkLabel: { fontSize: 13, fontWeight: "600", marginTop: 4 },
  primaryButton: {
    height: 50,
    borderRadius: 14,
    alignItems: "center",
    justifyContent: "center",
    paddingHorizontal: 24,
  },
  saveButton: { marginTop: 16 },
  primaryLabel: { color: "#FFFFFF", fontSize: 15, fontWeight: "700" },
  itemCard: { borderRadius: 16, borderWidth: StyleSheet.hairlineWidth, padding: 12, marginTop: 12 },
  itemHeader: { flexDirection: "row", gap: 10, alignItems: "flex-start" },
  itemName: { fontSize: 14, fontWeight: "700" },
  itemMeta: { fontSize: 11, marginTop: 2 },
  gramsRow: { flexDirection: "row", alignItems: "center", gap: 12, marginTop: 10 },
  inputWrapper: {
    flexDirection: "row",
    alignItems: "center",
    width: 110,
    height: 44,
    borderRadius: 12,
    borderWidth: 1,
    paddingHorizontal: 12,
  },
  input: { flex: 1, fontSize: 16, fontWeight: "700", padding: 0 },
  inputUnit: { fontSize: 13, fontWeight: "600" },
  itemValues: { flex: 1, alignItems: "flex-end" },
  itemCalories: { fontSize: 16, fontWeight: "800" },
  totalsCard: { borderRadius: 16, borderWidth: StyleSheet.hairlineWidth, padding: 14, marginTop: 16 },
  totalsLabel: { fontSize: 12, fontWeight: "600" },
  totalsCalories: { fontSize: 24, fontWeight: "800", marginTop: 4 },
  macroText: { fontSize: 12, fontWeight: "600", marginTop: 6 },
  hint: { fontSize: 12, fontWeight: "600", marginTop: 8 },
  preview: { width: "100%", maxHeight: 360, borderRadius: 16, marginTop: 14 },
  previewRow: { flexDirection: "row", gap: 12, marginTop: 14 },
  secondaryButton: { height: 50, borderRadius: 14, borderWidth: 1, alignItems: "center", justifyContent: "center", paddingHorizontal: 18 },
  secondaryLabel: { fontSize: 15, fontWeight: "700" },
  nameRow: { flexDirection: "row", alignItems: "center", gap: 6 },
  renameRow: { flexDirection: "row", alignItems: "center", gap: 8 },
  renameInput: { flex: 1, height: 40, borderRadius: 10, borderWidth: 1, paddingHorizontal: 10, fontSize: 14 },
  formInput: { flex: 0, marginTop: 10 },
  chipRow: { flexDirection: "row", flexWrap: "wrap", gap: 6, marginTop: 10 },
  chip: { borderRadius: 18, borderWidth: 1, paddingHorizontal: 12, paddingVertical: 7 },
  chipLabel: { fontSize: 12, fontWeight: "700" },
  smallChip: { borderRadius: 14, borderWidth: 1, paddingHorizontal: 9, paddingVertical: 4 },
  smallChipLabel: { fontSize: 11, fontWeight: "600" },
  sectionLabel: { fontSize: 12, fontWeight: "700", marginTop: 16 },
  addRow: { flexDirection: "row", alignItems: "center", gap: 6, marginTop: 14, alignSelf: "flex-start" },
  searchBox: { marginTop: 10, gap: 6 },
  searchItem: { borderTopWidth: StyleSheet.hairlineWidth, paddingVertical: 8 },
  searchName: { fontSize: 13, fontWeight: "600" },
  footerNotice: { marginTop: 10, textAlign: "center" },
});
