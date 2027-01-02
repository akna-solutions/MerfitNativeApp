import {
  AnimationClip,
  AnimationMixer,
  BufferGeometry,
  Color,
  DirectionalLight,
  Float32BufferAttribute,
  HemisphereLight,
  LoopOnce,
  LoopRepeat,
  MathUtils,
  Mesh,
  MeshBasicMaterial,
  NeutralToneMapping,
  PerspectiveCamera,
  RingGeometry,
  Scene,
  WebGLRenderer,
  type AnimationAction,
  type MeshStandardMaterial,
  type Object3D,
} from "three";

import { CHARACTER_ANIMATIONS, CHARACTER_MODEL } from "../registry";
import type { CharacterAnimation, CharacterView } from "../types";
import { cameraDistance, stepWeights } from "./blending";
import { loadGlb } from "./loadGlb";
import { applyStudioLook, KEY_LIGHT, RIM_LIGHT, SKY_LIGHT } from "./materials";

const FOV = 24;
/** Ayakkabi tabaninin model icindeki yuksekligi. */
const FLOOR_Y = -0.016;
const DEFAULT_TILT = 0.06;
const FACE_TRACK = ".morphTargetInfluences";

/** Uygulamanin kullandigi GL yuzeyi: expo-gl baglami (native) veya tarayici WebGL2 baglami. */
export type CharacterGL = WebGL2RenderingContext & { endFrameEXP: () => void };

export type CharacterSceneEvents = {
  /** Dongulu animasyon bir turu tamamladi (orn. bir tekrar). */
  onLoop?: (animation: CharacterAnimation) => void;
  /** Tek seferlik animasyon bitti. */
  onFinished?: (animation: CharacterAnimation) => void;
};

/**
 * Karakterin 3D sahnesi. React'ten bagimsizdir: GLView disinda bir yuzeye gecilirse (orn. Filament)
 * degisecek tek yer burasidir.
 */
export class CharacterScene {
  private readonly renderer: WebGLRenderer;
  private readonly scene = new Scene();
  private readonly camera = new PerspectiveCamera(FOV, 1, 0.1, 30);
  private readonly actions = new Map<CharacterAnimation, AnimationAction>();
  /** Animasyon dosyasindan gelen ekipman (halter, bench...); karakterle ayni kokte durur. */
  private readonly props = new Map<CharacterAnimation, Object3D>();
  private readonly floor: Mesh[];
  private readonly weights = new Map<string, number>();
  private mixer: AnimationMixer | null = null;
  private model: Object3D | null = null;
  private faceMeshes: string[] = [];
  private current: CharacterAnimation | null = null;
  private view: CharacterView | null = null;
  private disposed = false;

  constructor(
    private readonly gl: CharacterGL,
    background: string,
    accent: string,
    private readonly events: CharacterSceneEvents,
  ) {
    this.renderer = new WebGLRenderer({ canvas: canvasFor(gl), context: gl, antialias: true });
    this.renderer.toneMapping = NeutralToneMapping;
    this.renderer.toneMappingExposure = 1.3;
    this.renderer.setPixelRatio(1);
    this.scene.background = new Color(background);

    this.scene.add(new HemisphereLight(SKY_LIGHT.sky, SKY_LIGHT.ground, SKY_LIGHT.intensity));
    const key = new DirectionalLight(KEY_LIGHT.color, KEY_LIGHT.intensity);
    key.position.set(...KEY_LIGHT.position);
    // Arkadan gelen mavi isik: siyah kiyafeti zeminden ayirir ve marka rengini tasir.
    const rim = new DirectionalLight(RIM_LIGHT.color, RIM_LIGHT.intensity);
    rim.position.set(...RIM_LIGHT.position);
    this.floor = [floorShadow(), floorRing(accent)];
    this.scene.add(key, rim, ...this.floor);
  }

  async load(): Promise<void> {
    const gltf = await loadGlb(CHARACTER_MODEL);
    if (this.disposed) {
      disposeTree(gltf.scene);
      return;
    }
    gltf.scene.traverse((object) => {
      const mesh = object as Mesh;
      if (!mesh.isMesh) return;
      prepareMesh(mesh);
      if (mesh.morphTargetInfluences) this.faceMeshes.push(mesh.name);
    });
    this.model = gltf.scene;
    this.mixer = new AnimationMixer(gltf.scene);
    this.mixer.addEventListener("loop", ({ action }) => {
      if (this.current && this.actions.get(this.current) === action) this.events.onLoop?.(this.current);
    });
    this.mixer.addEventListener("finished", ({ action }) => {
      if (this.current && this.actions.get(this.current) === action) this.events.onFinished?.(this.current);
    });
    this.scene.add(gltf.scene);
  }

  /** Animasyona yumusak gecer. Klip ilk kullanimda yuklenir; yuklenene kadar mevcut animasyon surer. */
  async play(name: CharacterAnimation): Promise<void> {
    const mixer = this.mixer;
    const model = this.model;
    if (!mixer || !model) return;
    let action = this.actions.get(name);
    if (!action) {
      const gltf = await loadGlb(CHARACTER_ANIMATIONS[name].source);
      if (this.disposed) {
        disposeTree(gltf.scene);
        return;
      }
      const ready = this.actions.get(name);
      if (!ready) this.attachProps(name, gltf.scene, model);
      action = ready ?? mixer.clipAction(this.prepareClip(gltf.animations[0]), model);
      const { loop } = CHARACTER_ANIMATIONS[name];
      action.setLoop(loop ? LoopRepeat : LoopOnce, loop ? Infinity : 1);
      // Biten tek seferlik hareket son karesinde durur; sonraki animasyona oradan gecilir.
      action.clampWhenFinished = true;
      this.actions.set(name, action);
    }
    action.reset().play();
    action.setEffectiveWeight(this.weights.get(name) ?? 0);
    this.current = name;
  }

  render(deltaSec: number): void {
    if (this.disposed) return;
    const delta = Math.min(deltaSec, 0.1);
    if (this.current) {
      const definition = CHARACTER_ANIMATIONS[this.current];
      // Ilk animasyon gecissiz baslar; sonrakiler fadeIn suresince karisir.
      stepWeights(this.weights, this.current, delta, this.weights.size === 0 ? 0 : definition.fadeIn);
      for (const [name, action] of this.actions) {
        const weight = this.weights.get(name) ?? 0;
        action.setEffectiveWeight(weight);
        if (weight === 0 && name !== this.current && action.isRunning()) action.stop();
      }
      for (const [name, group] of this.props) group.visible = name === this.current;
      for (const mesh of this.floor) mesh.visible = definition.view.floor !== false;
      this.frame(definition.view, delta);
    }
    this.mixer?.update(delta);
    this.renderer.render(this.scene, this.camera);
    this.gl.endFrameEXP();
  }

  dispose(): void {
    if (this.disposed) return;
    this.disposed = true;
    this.mixer?.stopAllAction();
    disposeTree(this.scene);
    this.renderer.dispose();
  }

  /** Ekipmani modele tasir; klip kanallari dugumleri adiyla bulur, bu yuzden klip baglanmadan once eklenir. */
  private attachProps(name: CharacterAnimation, source: Object3D, model: Object3D): void {
    const group = findProps(source);
    if (!group) return;
    group.visible = false;
    group.traverse((object) => {
      if ((object as Mesh).isMesh) prepareMesh(object as Mesh);
    });
    model.add(group);
    this.props.set(name, group);
  }

  /** Ifade (gulumseme, goz kirpma) kanalini dosyadaki taslaktan modelin yuz parcalarina baglar. */
  private prepareClip(clip: AnimationClip): AnimationClip {
    const tracks = clip.tracks.flatMap((track) => {
      if (!track.name.endsWith(FACE_TRACK)) return [track];
      return this.faceMeshes.map((mesh) => {
        const copy = track.clone();
        copy.name = `${mesh}${FACE_TRACK}`;
        return copy;
      });
    });
    return new AnimationClip(clip.name, clip.duration, tracks);
  }

  private frame(target: CharacterView, delta: number): void {
    const width = this.gl.drawingBufferWidth;
    const height = this.gl.drawingBufferHeight;
    const canvas = this.renderer.domElement;
    if (canvas.width !== width || canvas.height !== height || !this.view) {
      this.renderer.setSize(width, height, false);
      this.camera.aspect = width / Math.max(height, 1);
      this.camera.updateProjectionMatrix();
    }
    const from = this.view ?? target;
    const t = this.view ? 1 - Math.exp(-delta * 6) : 1;
    const view = {
      centerY: MathUtils.lerp(from.centerY, target.centerY, t),
      height: MathUtils.lerp(from.height, target.height, t),
      width: MathUtils.lerp(from.width, target.width, t),
      yaw: MathUtils.lerp(from.yaw, target.yaw, t),
      centerX: MathUtils.lerp(from.centerX ?? 0, target.centerX ?? 0, t),
      tilt: MathUtils.lerp(from.tilt ?? DEFAULT_TILT, target.tilt ?? DEFAULT_TILT, t),
    };
    this.view = view;
    const distance = cameraDistance(view, this.camera.aspect, FOV);
    this.camera.position.set(view.centerX, view.centerY + distance * view.tilt, distance);
    this.camera.lookAt(view.centerX, view.centerY, 0);
    if (this.model) this.model.rotation.y = MathUtils.degToRad(view.yaw);
  }
}

function prepareMesh(mesh: Mesh): void {
  // Iskeletli mesh'in sinir kutusu dinlenme pozuna gore hesaplanir; karakter ve ekipman zaten hep karede.
  mesh.frustumCulled = false;
  (Array.isArray(mesh.material) ? mesh.material : [mesh.material]).forEach(applyStudioLook);
}

/** Ekipman dugumu: tools/character/glb3.py "P_<klip>_props" adiyla yazar. */
function findProps(source: Object3D): Object3D | null {
  let found: Object3D | null = null;
  source.traverse((object) => {
    if (/^P_.+_props$/.test(object.name)) found = object;
  });
  return found;
}

/** three bir canvas bekler; React Native'de canvas yoktur, cizim dogrudan GL baglamina gider. */
function canvasFor(gl: CharacterGL): HTMLCanvasElement {
  if (gl.canvas && "getContext" in gl.canvas) return gl.canvas as HTMLCanvasElement;
  return {
    width: gl.drawingBufferWidth,
    height: gl.drawingBufferHeight,
    style: {},
    addEventListener: () => {},
    removeEventListener: () => {},
    getContext: () => gl,
  } as unknown as HTMLCanvasElement;
}

function withAlpha(geometry: BufferGeometry, color: Color, alphaAt: (x: number, y: number) => number): BufferGeometry {
  const position = geometry.getAttribute("position");
  const colors: number[] = [];
  for (let i = 0; i < position.count; i += 1) {
    colors.push(color.r, color.g, color.b, alphaAt(position.getX(i), position.getY(i)));
  }
  geometry.setAttribute("color", new Float32BufferAttribute(colors, 4));
  geometry.rotateX(-Math.PI / 2);
  return geometry;
}

const floorMaterial = () => new MeshBasicMaterial({ vertexColors: true, transparent: true, depthWrite: false });

/** Zemindeki yumusak golge (golge haritasi yerine: ucuz ve her cihazda calisir). */
function floorShadow(): Mesh {
  const circle = new RingGeometry(0.0001, 0.48, 40, 8);
  const shadow = new Mesh(
    withAlpha(circle, new Color("#1B2540"), (x, y) => 0.34 * Math.max(0, 1 - Math.hypot(x, y) / 0.48) ** 1.5),
    floorMaterial(),
  );
  shadow.position.y = FLOOR_Y;
  return shadow;
}

/** Karakterin durdugu ince elektrik mavisi halka. */
function floorRing(accent: string): Mesh {
  const ring = new Mesh(
    withAlpha(new RingGeometry(0.505, 0.517, 72, 1), new Color(accent), () => 0.55),
    floorMaterial(),
  );
  ring.position.y = FLOOR_Y + 0.001;
  return ring;
}

function disposeTree(root: Object3D): void {
  root.traverse((object) => {
    const mesh = object as Mesh;
    if (!mesh.isMesh) return;
    mesh.geometry.dispose();
    const materials = Array.isArray(mesh.material) ? mesh.material : [mesh.material];
    materials.forEach((material) => {
      const { map, normalMap } = material as MeshStandardMaterial;
      map?.dispose();
      normalMap?.dispose();
      material.dispose();
    });
  });
}
