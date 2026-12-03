/**
 * The 3D card: a base panel (inside right / back) and a cover (front /
 * inside left) hinged on its left edge, with snow and sparkles around it.
 *
 * Tap or click the card to open or close it; drag to turn it. Faces are
 * canvases painted by card-art.ts and uploaded as textures, about 30 times a
 * second for the animated ones.
 */
import {
  AdditiveBlending,
  AmbientLight,
  BoxGeometry,
  BufferAttribute,
  BufferGeometry,
  CanvasTexture,
  Color,
  DirectionalLight,
  Group,
  HemisphereLight,
  Material,
  Mesh,
  MeshStandardMaterial,
  PerspectiveCamera,
  PointLight,
  Points,
  PointsMaterial,
  SRGBColorSpace,
  Scene,
  Texture,
  WebGLRenderer,
} from 'three';

import { CardEffects } from '../../core/api/models';
import {
  CardDesign,
  CardText,
  FACE_HEIGHT,
  FACE_WIDTH,
  paintBack,
  paintFront,
  paintInsideLeft,
  paintInsideRight,
} from './card-art';
import { FrameSource } from './media-source';

const W = 2.5;
const H = 3.5;
const THICKNESS = 0.012;
const FOV = 32;
const OPEN_ANGLE = Math.PI * 0.96;
const OPEN_SECONDS = 1.4;
const TEXTURE_FPS = 30;

export interface CardSceneState {
  design: CardDesign;
  text: CardText;
  effects: CardEffects;
  frontMedia: FrameSource | null;
  insideMedia: FrameSource | null;
}

interface Face {
  canvas: HTMLCanvasElement;
  ctx: CanvasRenderingContext2D;
  texture: CanvasTexture;
  material: MeshStandardMaterial;
}

const ease = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);

function makeFace(): Face {
  const canvas = document.createElement('canvas');
  canvas.width = FACE_WIDTH;
  canvas.height = FACE_HEIGHT;
  const ctx = canvas.getContext('2d')!;
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  texture.anisotropy = 4;
  const material = new MeshStandardMaterial({ map: texture, roughness: 0.82, metalness: 0 });
  return { canvas, ctx, texture, material };
}

function dotTexture(): Texture {
  const canvas = document.createElement('canvas');
  canvas.width = canvas.height = 64;
  const ctx = canvas.getContext('2d')!;
  const g = ctx.createRadialGradient(32, 32, 0, 32, 32, 32);
  g.addColorStop(0, 'rgba(255,255,255,1)');
  g.addColorStop(0.4, 'rgba(255,255,255,0.8)');
  g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g;
  ctx.fillRect(0, 0, 64, 64);
  const texture = new CanvasTexture(canvas);
  texture.colorSpace = SRGBColorSpace;
  return texture;
}

export class CardScene {
  static isSupported(): boolean {
    try {
      const canvas = document.createElement('canvas');
      return !!(canvas.getContext('webgl2') || canvas.getContext('webgl'));
    } catch {
      return false;
    }
  }

  /** Called when the card opens or closes from a tap on the card itself. */
  onToggle: ((open: boolean) => void) | null = null;

  private readonly renderer: WebGLRenderer;
  private readonly scene = new Scene();
  private readonly camera = new PerspectiveCamera(FOV, 1, 0.1, 100);
  private readonly card = new Group();
  private readonly cover = new Group();
  private readonly faces = {
    front: makeFace(),
    insideLeft: makeFace(),
    insideRight: makeFace(),
    back: makeFace(),
  };
  private readonly edge = new MeshStandardMaterial({ color: '#f4efe6', roughness: 0.9 });
  private readonly snow: Points;
  private readonly sparkles: Points;
  private readonly sparklePhases: Float32Array;
  private readonly accentLight = new PointLight('#ffd27a', 6, 12);
  private readonly resizeObserver: ResizeObserver;
  private readonly reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;

  private state: CardSceneState | null = null;
  private staticDirty = true;
  private open = false;
  private progress = 0; // 0 closed .. 1 open
  private lastTexture = -1;
  private started = performance.now();
  private last = performance.now();
  private drag: { x: number; y: number; moved: boolean; id: number } | null = null;
  private turnY = 0;
  private turnX = 0;
  private disposed = false;

  constructor(
    private readonly container: HTMLElement,
    private readonly interactive = true,
  ) {
    this.renderer = new WebGLRenderer({
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance',
    });
    this.renderer.setPixelRatio(Math.min(devicePixelRatio || 1, 2));
    this.renderer.outputColorSpace = SRGBColorSpace;
    this.renderer.domElement.style.touchAction = interactive ? 'none' : 'auto';
    this.renderer.domElement.setAttribute('role', 'img');
    container.appendChild(this.renderer.domElement);

    this.scene.add(new HemisphereLight('#ffffff', '#445', 1.1));
    this.scene.add(new AmbientLight('#ffffff', 0.35));
    const key = new DirectionalLight('#ffffff', 1.6);
    key.position.set(2.5, 3, 6);
    this.scene.add(key);
    this.accentLight.position.set(-2.5, 1.5, 3);
    this.scene.add(this.accentLight);

    const box = new BoxGeometry(W, H, THICKNESS);
    const base = new Mesh(box, [
      this.edge,
      this.edge,
      this.edge,
      this.edge,
      this.faces.insideRight.material,
      this.faces.back.material,
    ]);
    const coverMesh = new Mesh(box, [
      this.edge,
      this.edge,
      this.edge,
      this.edge,
      this.faces.front.material,
      this.faces.insideLeft.material,
    ]);
    coverMesh.position.x = W / 2;
    this.cover.position.set(-W / 2, 0, THICKNESS * 1.05);
    this.cover.add(coverMesh);
    this.card.add(base, this.cover);
    this.scene.add(this.card);

    const dot = dotTexture();
    this.snow = this.makeSnow(dot);
    const sparkles = this.makeSparkles(dot);
    this.sparkles = sparkles.points;
    this.sparklePhases = sparkles.phases;
    this.scene.add(this.snow, this.sparkles);

    this.camera.position.set(0, 0, 8);
    this.resizeObserver = new ResizeObserver(() => this.resize());
    this.resizeObserver.observe(container);
    this.resize();

    if (interactive) this.listen();
    this.renderer.setAnimationLoop(() => this.tick());
  }

  update(state: CardSceneState): void {
    this.state = state;
    this.staticDirty = true;
    this.lastTexture = -1;
    this.accentLight.color = new Color(state.design.palette.accent);
    (this.sparkles.material as PointsMaterial).color = new Color(state.design.palette.accent);
    this.edge.color = new Color(state.design.palette.inside);
    this.snow.visible = state.effects.snow;
    this.sparkles.visible = state.effects.sparkles;
  }

  setOpen(open: boolean, animate = true): void {
    this.open = open;
    if (!animate || this.reducedMotion) this.progress = open ? 1 : 0;
  }

  get isOpen(): boolean {
    return this.open;
  }

  dispose(): void {
    this.disposed = true;
    this.renderer.setAnimationLoop(null);
    this.resizeObserver.disconnect();
    this.scene.traverse((object) => {
      const mesh = object as Mesh;
      mesh.geometry?.dispose();
      const materials = Array.isArray(mesh.material)
        ? mesh.material
        : mesh.material
          ? [mesh.material]
          : [];
      materials.forEach((material: Material) => {
        (material as MeshStandardMaterial).map?.dispose();
        material.dispose();
      });
    });
    Object.values(this.faces).forEach((face) => face.texture.dispose());
    this.renderer.dispose();
    this.renderer.domElement.remove();
  }

  // --- frame ---------------------------------------------------------------

  private tick(): void {
    if (this.disposed) return;
    const now = performance.now();
    const dt = Math.min(0.1, (now - this.last) / 1000);
    this.last = now;
    const t = this.reducedMotion ? 0 : (now - this.started) / 1000;

    // opening
    const target = this.open ? 1 : 0;
    if (this.progress !== target) {
      const step = dt / OPEN_SECONDS;
      this.progress =
        target > this.progress
          ? Math.min(1, this.progress + step)
          : Math.max(0, this.progress - step);
    }
    const p = ease(this.progress);
    this.cover.rotation.y = -OPEN_ANGLE * p;
    this.card.position.x = (W / 2) * p;

    // turning and idle float
    if (!this.drag) {
      this.turnY *= 0.96;
      this.turnX *= 0.96;
    }
    const float = this.reducedMotion ? 0 : 1;
    this.card.rotation.y = this.turnY + float * Math.sin(t * 0.6) * 0.07 * (1 - p * 0.6);
    this.card.rotation.x = this.turnX + float * Math.sin(t * 0.8) * 0.03;
    this.card.position.y = float * Math.sin(t * 1.1) * 0.05;

    this.fitCamera(p, dt);
    this.animateParticles(t, dt);
    this.paint(t);
    this.renderer.render(this.scene, this.camera);
  }

  private paint(t: number): void {
    const state = this.state;
    if (!state) return;
    const textureFrame = Math.floor(t * TEXTURE_FPS);
    if (textureFrame !== this.lastTexture) {
      this.lastTexture = textureFrame;
      // The cover only needs painting while it can be seen from the front, and the inside left once it is opening.
      if (this.progress < 0.95 || this.staticDirty) {
        paintFront(this.faces.front.ctx, state.design, state.text, t, state.frontMedia);
        this.faces.front.texture.needsUpdate = true;
      }
      if (this.progress > 0.05 || this.staticDirty) {
        paintInsideLeft(this.faces.insideLeft.ctx, state.design, state.text, t, state.insideMedia);
        this.faces.insideLeft.texture.needsUpdate = true;
      }
    }
    if (this.staticDirty) {
      this.staticDirty = false;
      paintInsideRight(this.faces.insideRight.ctx, state.design, state.text);
      paintBack(this.faces.back.ctx, state.design, state.text.language);
      this.faces.insideRight.texture.needsUpdate = true;
      this.faces.back.texture.needsUpdate = true;
    }
  }

  private fitCamera(p: number, dt: number): void {
    const aspect = this.camera.aspect;
    const halfV = Math.tan((FOV * Math.PI) / 360);
    const width = W * (1 + p) * 1.12;
    const height = H * 1.12;
    const distance = Math.max(height / 2 / halfV, width / 2 / (halfV * aspect));
    this.camera.position.z += (distance - this.camera.position.z) * Math.min(1, dt * 4 + 0.02);
    this.camera.position.x = 0;
    this.camera.lookAt(0, 0, 0);
  }

  // --- particles -------------------------------------------------------------

  private makeSnow(dot: Texture): Points {
    const count = 450;
    const positions = new Float32Array(count * 3);
    for (let i = 0; i < count; i++) {
      positions[i * 3] = (Math.random() - 0.5) * 12;
      positions[i * 3 + 1] = (Math.random() - 0.5) * 9;
      positions[i * 3 + 2] = (Math.random() - 0.5) * 6 - 0.5;
    }
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(positions, 3));
    const material = new PointsMaterial({
      size: 0.07,
      map: dot,
      transparent: true,
      depthWrite: false,
      opacity: 0.9,
      color: '#ffffff',
    });
    return new Points(geometry, material);
  }

  private makeSparkles(dot: Texture): { points: Points; phases: Float32Array } {
    const count = 140;
    const positions = new Float32Array(count * 3);
    const colours = new Float32Array(count * 3);
    const phases = new Float32Array(count);
    for (let i = 0; i < count; i++) {
      const angle = Math.random() * Math.PI * 2;
      const radius = 1.9 + Math.random() * 1.8;
      positions[i * 3] = Math.cos(angle) * radius;
      positions[i * 3 + 1] = Math.sin(angle) * radius * 1.2;
      positions[i * 3 + 2] = (Math.random() - 0.5) * 2;
      phases[i] = Math.random() * Math.PI * 2;
    }
    const geometry = new BufferGeometry();
    geometry.setAttribute('position', new BufferAttribute(positions, 3));
    geometry.setAttribute('color', new BufferAttribute(colours, 3));
    const material = new PointsMaterial({
      size: 0.12,
      map: dot,
      transparent: true,
      depthWrite: false,
      blending: AdditiveBlending,
      vertexColors: true,
    });
    return { points: new Points(geometry, material), phases };
  }

  private animateParticles(t: number, dt: number): void {
    if (this.snow.visible && !this.reducedMotion) {
      const position = this.snow.geometry.getAttribute('position') as BufferAttribute;
      const array = position.array as Float32Array;
      for (let i = 0; i < array.length; i += 3) {
        array[i + 1] -= dt * (0.35 + ((i / 3) % 7) * 0.05);
        array[i] += Math.sin(t + i) * dt * 0.12;
        if (array[i + 1] < -4.5) array[i + 1] = 4.5;
      }
      position.needsUpdate = true;
    }
    if (this.sparkles.visible) {
      const colour = this.sparkles.geometry.getAttribute('color') as BufferAttribute;
      const array = colour.array as Float32Array;
      for (let i = 0; i < this.sparklePhases.length; i++) {
        const brightness = this.reducedMotion
          ? 0.6
          : Math.max(0, Math.sin(t * 2.4 + this.sparklePhases[i])) ** 3;
        array[i * 3] = array[i * 3 + 1] = array[i * 3 + 2] = brightness;
      }
      colour.needsUpdate = true;
      this.sparkles.rotation.z = t * 0.03;
    }
  }

  // --- input -----------------------------------------------------------------

  private listen(): void {
    const element = this.renderer.domElement;
    element.style.cursor = 'grab';
    element.addEventListener('pointerdown', (event) => {
      this.drag = { x: event.clientX, y: event.clientY, moved: false, id: event.pointerId };
      element.setPointerCapture(event.pointerId);
      element.style.cursor = 'grabbing';
    });
    element.addEventListener('pointermove', (event) => {
      if (!this.drag || event.pointerId !== this.drag.id) return;
      const dx = event.clientX - this.drag.x;
      const dy = event.clientY - this.drag.y;
      if (Math.abs(dx) + Math.abs(dy) > 6) this.drag.moved = true;
      this.turnY = Math.max(-Math.PI, Math.min(Math.PI, this.turnY + dx * 0.008));
      this.turnX = Math.max(-0.6, Math.min(0.6, this.turnX + dy * 0.005));
      this.drag.x = event.clientX;
      this.drag.y = event.clientY;
    });
    const end = (event: PointerEvent) => {
      if (!this.drag || event.pointerId !== this.drag.id) return;
      const tapped = !this.drag.moved;
      this.drag = null;
      element.style.cursor = 'grab';
      if (tapped && event.type === 'pointerup') {
        this.setOpen(!this.open);
        this.onToggle?.(this.open);
      }
    };
    element.addEventListener('pointerup', end);
    element.addEventListener('pointercancel', end);
  }

  private resize(): void {
    const width = Math.max(1, this.container.clientWidth);
    const height = Math.max(1, this.container.clientHeight);
    this.renderer.setSize(width, height, false);
    this.renderer.domElement.style.width = '100%';
    this.renderer.domElement.style.height = '100%';
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
  }
}
