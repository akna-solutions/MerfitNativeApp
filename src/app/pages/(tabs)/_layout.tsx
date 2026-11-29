import { Tabs, useRouter } from "expo-router";
import { useState } from "react";
import { Easing, View } from "react-native";

import {
    BottomNavigation,
    NavTab,
    NavVariant,
    navItemSize,
} from "../dashboard/components/BottomNavigation";
import { useReducedMotion } from "../../../shared/motion/useReducedMotion";
import { CircleReveal, RevealLoader, RevealOrigin } from "../../../shared/navigation/CircleReveal";
import { circleTab, navbarRoute } from "../../../shared/navigation/navbarRoutes";
import { BRAND_BLACK } from "../../../shared/brand/brandMark";
import { useStore } from "../../../features/store/hooks";
import { AuthReason, useRequireAuth } from "../../../shared/auth/access";

// Yuvarlak buton gecisinde marka siyahi ekranda hedef bolumun yazi logosu ve kisa aciklamasi (bkz. CircleReveal).
const LOADERS: Partial<Record<NavTab, RevealLoader>> = {
  store: { brand: "shop", title: "MB Shop", description: "TAKVİYE · EKİPMAN · KAMPANYA" },
  home: { brand: "fit", title: "MB Fit", description: "ANTRENMAN · BESLENME · İLERLEME" },
};

// Tab route dosya adları ile navbar'daki NavTab id'leri birebir aynı değil
// ("dashboard" dosyası "home" tab'ına karşılık geliyor), bu yüzden ikisi
// arasında çeviri yapıyoruz. "progress" artık navbar'da bir menü değil; ana sayfanın sağ üstünden
// açılır ve ana sayfanın parçası gibi göründüğü için "home" vurgulanır.
const ROUTE_TO_TAB: Record<string, NavTab> = {
  dashboard: "home",
  workouts: "workouts",
  nutrition: "nutrition",
  store: "store",
  "store-categories": "categories",
  "store-cart": "cart",
  "store-profile": "profile",
  progress: "home",
  profile: "profile",
};

// Store bolumunun sekmeleri: bunlardayken navbar Store gorunumune gecer. Kategoriler ve Sepetim de birer sekmedir;
// boylece navbar ekranla birlikte kaymaz, yerinde sabit kalir. Store profili navbar'da degil, Store ana sayfasinin
// sag ustundeki profil butonundan acilir; acikken navbar'da hicbir menu secili gorunmez.
const STORE_ROUTES = new Set(["store", "store-categories", "store-cart", "store-profile"]);

// Misafir modu: bu navbar menuleri uyelere ozeldir. Misafir dokundugunda ekran degismez; nedenini anlatan
// Login / Register ekrani acilir ve giristen sonra o menuye donulur. Ana sayfa, Antrenman ve MB Shop herkese aciktir.
const MEMBER_ONLY_TABS: Partial<Record<NavTab, AuthReason>> = {
  nutrition: "nutrition",
  cart: "cart",
  profile: "profile",
};

export default function TabsLayout() {
  const reducedMotion = useReducedMotion();
  const router = useRouter();
  const { isLoading: storeLoading } = useStore();
  const requireAuth = useRequireAuth();
  // Yuvarlak navbar butonundan (Store / uygulamaya don) buyuyen daire animasyonu; null iken animasyon yoktur.
  const [reveal, setReveal] = useState<{ origin: RevealOrigin; target: NavTab; variant: NavVariant } | null>(null);
  return (
    <View style={{ flex: 1 }}>
    <Tabs
      screenOptions={{
        headerShown: false,
        // Sekmeler arasi kisa, yumusak kayma; "Hareketi azalt" acikken animasyonsuz.
        animation: reducedMotion ? "none" : "shift",
        transitionSpec: { animation: "timing", config: { duration: 220, easing: Easing.out(Easing.cubic) } },
      }}
      tabBar={({ state }) => {
        const activeRouteName = state.routes[state.index].name;
        const active = ROUTE_TO_TAB[activeRouteName] ?? "home";
        // Store sekmesindeyken navbar Store'a ozel menuleri (Anasayfa, Kategoriler, Siparislerim, Profilim) gosterir.
        const variant: NavVariant = STORE_ROUTES.has(activeRouteName) ? "store" : "main";

        return (
          <BottomNavigation
            variant={variant}
            active={active}
            // tabBar render-prop'undaki `navigation`'a baglanmak yerine router kullaniyoruz;
            // boylece prop eksik/bayat geldiginde bile gecis calisir.
            onChange={(tab) => {
              const target = navbarRoute(tab, variant);
              const reason = MEMBER_ONLY_TABS[tab];
              if (!reason) {
                router.navigate(target);
                return;
              }
              requireAuth(reason, () => router.navigate(target), { returnTo: target as unknown as string });
            }}
            // "Hareketi azalt" acikken daire animasyonu atlanir, gecis dogrudan yapilir.
            onCircleOpen={reducedMotion ? undefined : (origin) => setReveal({ origin, target: circleTab(variant), variant })}
          />
        );
      }}
    >
      <Tabs.Screen name="dashboard" />
      <Tabs.Screen name="workouts" />
      <Tabs.Screen name="nutrition" />
      <Tabs.Screen name="store" />
      <Tabs.Screen name="store-categories" />
      <Tabs.Screen name="store-cart" />
      <Tabs.Screen name="store-profile" />
      <Tabs.Screen name="progress" />
      <Tabs.Screen name="profile" />
    </Tabs>
    <CircleReveal
      origin={reveal?.origin ?? null}
      baseSize={reveal ? navItemSize(reveal.variant) : undefined}
      // Iki yone de gecis ekrani acilis ekraniyla ayni marka siyahi; ortada hedef bolumun yazi logosu durur.
      color={BRAND_BLACK}
      onCovered={() => reveal && router.navigate(navbarRoute(reveal.target, reveal.variant))}
      onDone={() => setReveal(null)}
      // MB Shop'a geciste market, MB Fit'e donuste dambil ikonu doner; MB Shop verisi yuklenene kadar ortu kalkmaz.
      loader={reveal ? LOADERS[reveal.target] : undefined}
      ready={reveal?.target === "store" ? !storeLoading : true}
    />
    </View>
  );
}
