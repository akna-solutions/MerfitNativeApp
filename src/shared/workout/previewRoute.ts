import type { Href } from "expo-router";

/**
 * Antrenman detay onizlemesi (salt okunur; misafire acik): aciklama, egzersizler, gorseller. Antrenmana baslamak
 * (set kaydi, gecmis) uyelik ister; bkz. app/pages/workout/preview/[id].tsx.
 */
export function workoutPreviewHref(id: string | number, title?: string): Href {
  return {
    pathname: "/pages/workout/preview/[id]",
    params: { id: String(id), ...(title ? { title } : {}) },
  } as unknown as Href;
}
