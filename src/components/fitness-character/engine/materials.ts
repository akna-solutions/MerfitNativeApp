import { Color, type Material, type MeshStandardMaterial } from "three";

/** Karakterin durdugu studyo: isik yonleri dunya uzayindadir, sahnedeki isiklarla aynidir. */
export const KEY_LIGHT = { color: 0xffeedd, intensity: 2.35, position: [1.7, 2.7, 3] as const };
export const RIM_LIGHT = { color: 0x8fb4ff, intensity: 1.9, position: [-2.2, 2.1, -2.2] as const };
export const SKY_LIGHT = { sky: 0xffffff, ground: 0xe0d8d6, intensity: 1.5 };

type Look = {
  /** Kenarlarda yumusak isik: kumasta hav, tende tuy etkisi. */
  sheen: [color: number, strength: number, power: number];
  /** Studyo softbox yansimasi. */
  gloss: [strength: number, sharpness: number];
  /** Isik gecirgenligi: terminatorde sicak gecis. */
  scatter?: [color: number, strength: number];
  /** Tel yonune gore kayan sac parlamasi. */
  strand?: boolean;
};

const LOOKS: Record<string, Look> = {
  skin: { sheen: [0xffc9a8, 0.16, 3], gloss: [0.09, 0.35], scatter: [0xff5a36, 0.28] },
  cloth: { sheen: [0x9fb2dc, 0.2, 1.7], gloss: [0, 0] },
  hair: { sheen: [0xb58a68, 0.08, 3], gloss: [0, 0], strand: true },
  fur: { sheen: [0xb58a68, 0.03, 3], gloss: [0, 0], strand: true },
  shoe: { sheen: [0xdfe8ff, 0.08, 3], gloss: [0.08, 0.5] },
  solid: { sheen: [0xdfe8ff, 0.07, 3], gloss: [0.03, 0.4] },
  eye: { sheen: [0xffffff, 0.02, 3], gloss: [0.55, 0.9] },
  gloss: { sheen: [0xffffff, 0.05, 3], gloss: [0.6, 0.9] },
};

const glsl = (value: number) => value.toFixed(4);
const rgb = (hex: number) => {
  const color = new Color(hex);
  return `vec3(${glsl(color.r)}, ${glsl(color.g)}, ${glsl(color.b)})`;
};
const direction = (position: readonly [number, number, number]) => `normalize(vec3(${position.map(glsl).join(", ")}))`;

/**
 * Standart malzemenin ustune studyo gorunumu ekler. Doku, yansima haritasi veya golge haritasi kullanmaz;
 * yalnizca golgelendirici hesabidir, bu yuzden expo-gl'de ek bir uzanti gerektirmez.
 */
export function applyStudioLook(material: Material): void {
  const look = LOOKS[material.name];
  if (!look || !(material as MeshStandardMaterial).isMeshStandardMaterial) return;
  material.customProgramCacheKey = () => `mbfit-${material.name}`;
  material.onBeforeCompile = (shader) => {
    if (look.strand) {
      shader.vertexShader = shader.vertexShader
        .replace("#include <common>", "#include <common>\nattribute vec4 _strand;\nvarying vec3 vStrand;")
        .replace(
          "#include <skinnormal_vertex>",
          "#include <skinnormal_vertex>\nvStrand = normalize((modelViewMatrix * skinMatrix * vec4(_strand.xyz, 0.0)).xyz);",
        );
      shader.fragmentShader = shader.fragmentShader.replace("#include <common>", "#include <common>\nvarying vec3 vStrand;");
    }
    shader.fragmentShader = shader.fragmentShader.replace("#include <opaque_fragment>", `${studioChunk(look)}\n#include <opaque_fragment>`);
  };
}

function studioChunk(look: Look): string {
  const [sheenColor, sheen, sheenPower] = look.sheen;
  const [gloss, sharpness] = look.gloss;
  const lines = [
    "vec3 mbV = normalize(vViewPosition);",
    `vec3 mbKey = normalize((viewMatrix * vec4(${direction(KEY_LIGHT.position)}, 0.0)).xyz);`,
    // Renk kanalinin en parlak degeri, koyuluga pisirilmis ortam golgesini de tasir.
    "float mbFacing = clamp(dot(normal, mbV), 0.0, 1.0);",
    "vec3 mbUp = normalize((viewMatrix * vec4(0.0, 1.0, 0.0, 0.0)).xyz);",
    "float mbSky = 0.5 + 0.5 * dot(normal, mbUp);",
    `outgoingLight += ${rgb(sheenColor)} * ${glsl(sheen)} * pow(1.0 - mbFacing, ${glsl(sheenPower)}) * (0.35 + 0.65 * mbSky);`,
  ];
  if (look.scatter) {
    const [color, strength] = look.scatter;
    lines.push(
      "float mbWrap = dot(normal, mbKey);",
      `outgoingLight += diffuseColor.rgb * ${rgb(color)} * ${glsl(strength)} * smoothstep(-0.45, 0.05, mbWrap) * (1.0 - smoothstep(0.05, 0.6, mbWrap));`,
    );
  }
  if (gloss > 0) {
    lines.push(
      "vec3 mbR = reflect(-mbV, normal);",
      // Yuksekte genis bir softbox ve karsisinda zayif bir dolgu paneli.
      `float mbEdge = mix(0.45, 0.04, ${glsl(sharpness)});`,
      "vec2 mbBox = abs(vec2(dot(mbR, normalize(cross(mbUp, mbKey))) + 0.05, dot(mbR, mbUp) - 0.55)) - vec2(0.24, 0.2);",
      "float mbPanel = (1.0 - smoothstep(-mbEdge, mbEdge, max(mbBox.x, mbBox.y))) * step(0.0, mbR.z + 0.3);",
      `outgoingLight += vec3(${glsl(gloss)}) * mbPanel * (0.25 + 0.75 * pow(1.0 - mbFacing, 2.0));`,
    );
  }
  if (look.strand) {
    lines.push(
      "vec3 mbH = normalize(mbKey + mbV);",
      "vec3 mbT = normalize(vStrand + normal * 0.12);",
      "float mbTH = dot(mbT, mbH);",
      "float mbLit = smoothstep(-0.2, 0.5, dot(normal, mbKey));",
      "float mbS = sqrt(max(0.0, 1.0 - mbTH * mbTH));",
      "outgoingLight += mbLit * (diffuseColor.rgb * 1.5 * pow(mbS, 14.0) + vec3(0.10, 0.07, 0.05) * pow(mbS, 90.0)) * (0.3 + 0.7 * mbSky);",
    );
  }
  return lines.join("\n");
}
