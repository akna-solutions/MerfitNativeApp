import { File, Paths } from "expo-file-system";
import { DataTexture, LinearFilter, LinearMipmapLinearFilter } from "three";
import type { GLTFLoaderPlugin, GLTFParser } from "three/examples/jsm/loaders/GLTFLoader.js";

type GltfImage = { name: string; bufferView: number; mimeType: string; extras: { width: number; height: number } };
type GltfJson = { textures: { source: number }[]; images: GltfImage[] };

/**
 * GLB icindeki dokulari React Native'de yukler. Tarayicidaki Blob/Image yolu burada yoktur; expo-gl ise
 * yerel bir JPG/PNG dosyasini kendisi cozup dokuya yazabilir. Bu yuzden gorsel once onbellege yazilir.
 */
export function nativeTexturePlugin(parser: GLTFParser): GLTFLoaderPlugin {
  const json = parser.json as GltfJson;
  return {
    name: "MBFIT_native_textures",
    loadTexture: async (index: number) => {
      const image = json.images[json.textures[index].source];
      const bytes = new Uint8Array((await parser.getDependency("bufferView", image.bufferView)) as ArrayBuffer);
      const extension = image.mimeType === "image/png" ? "png" : "jpg";
      // Boyut adin parcasidir: model guncellenince eski dosya kullanilmaz.
      const file = new File(Paths.cache, `mbfit-${image.name}-${bytes.byteLength}.${extension}`);
      if (!file.exists || file.size !== bytes.byteLength) file.write(bytes);
      return fileTexture(file.uri, image.extras.width, image.extras.height);
    },
  } as GLTFLoaderPlugin;
}

function fileTexture(localUri: string, width: number, height: number): DataTexture {
  // expo-gl, piksel dizisi yerine { localUri } nesnesini kabul eder.
  const texture = new DataTexture({ localUri } as unknown as Uint8Array<ArrayBuffer>, width, height);
  texture.magFilter = LinearFilter;
  texture.minFilter = LinearMipmapLinearFilter;
  texture.generateMipmaps = true;
  texture.needsUpdate = true;
  return texture;
}
