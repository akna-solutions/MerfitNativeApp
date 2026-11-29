import { Redirect } from "expo-router";

/**
 * Uygulama acilisi: karsilama (Welcome) ekrani yoktur; herkes dogrudan ana sayfaya gelir. Oturum kontrolu
 * (AuthContext "loading") bitene kadar BrandSplash ekrani kapatir, bu yuzden ara ekran gecisi gorunmez.
 * Kayitli token varsa uye, yoksa misafir olarak devam edilir (bkz. (tabs)/dashboard.tsx).
 */
export default function Index() {
  return <Redirect href="/pages/dashboard" />;
}
