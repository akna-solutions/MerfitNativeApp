import { Asset } from "expo-asset";
import { File } from "expo-file-system";
import { Platform } from "react-native";
import { GLTFLoader, type GLTF } from "three/examples/jsm/loaders/GLTFLoader.js";

import { nativeTexturePlugin } from "./nativeTextures";

const buffers = new Map<number, Promise<ArrayBuffer>>();

async function readAsset(source: number): Promise<ArrayBuffer> {
  const asset = Asset.fromModule(source);
  if (Platform.OS === "web") {
    const response = await fetch(asset.uri);
    if (!response.ok) throw new Error(`Karakter dosyası okunamadı (${response.status}).`);
    return response.arrayBuffer();
  }
  await asset.downloadAsync();
  if (!asset.localUri) throw new Error("Karakter dosyası cihaza alınamadı.");
  return new File(asset.localUri).arrayBuffer();
}

/** Dosyayi bir kez okur; ekranlar arasi geciste model yeniden okunmaz. Basarisiz okuma onbellekte kalmaz. */
function assetBuffer(source: number): Promise<ArrayBuffer> {
  let pending = buffers.get(source);
  if (!pending) {
    pending = readAsset(source);
    buffers.set(source, pending);
    pending.catch(() => buffers.delete(source));
  }
  return pending;
}

export async function loadGlb(source: number): Promise<GLTF> {
  const loader = new GLTFLoader();
  if (Platform.OS !== "web") loader.register(nativeTexturePlugin);
  return loader.parseAsync(await assetBuffer(source), "");
}
