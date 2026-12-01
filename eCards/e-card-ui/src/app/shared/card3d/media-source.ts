/**
 * A picture on a card, drawable frame by frame onto a canvas.
 *
 * - Videos (MP4/WebM) play muted and looped.
 * - Animated GIF/WebP: canvases only ever draw a GIF's first frame, so the
 *   frames are decoded with WebCodecs' ImageDecoder (Chromium, Firefox) and
 *   played back with their own timings. Browsers without it show the first
 *   frame.
 * - Anything else is a still image.
 *
 * Media comes from the API's origin, so it is loaded with CORS
 * (`crossOrigin = 'anonymous'`); otherwise WebGL refuses it as a texture.
 */
export interface FrameSource {
  readonly width: number;
  readonly height: number;
  readonly animated: boolean;
  /** Draw the frame for time `t` (seconds), cover-fitted to the box. */
  draw(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, t: number): void;
  dispose(): void;
}

const MAX_FRAMES = 150;

function coverFit(
  ctx: CanvasRenderingContext2D,
  image: CanvasImageSource,
  sw: number,
  sh: number,
  x: number,
  y: number,
  w: number,
  h: number,
): void {
  if (!sw || !sh) return;
  const scale = Math.max(w / sw, h / sh);
  const cw = w / scale;
  const ch = h / scale;
  ctx.drawImage(image, (sw - cw) / 2, (sh - ch) / 2, cw, ch, x, y, w, h);
}

class StillSource implements FrameSource {
  readonly animated = false;
  constructor(private readonly image: HTMLImageElement | ImageBitmap) {}
  get width() {
    return this.image.width;
  }
  get height() {
    return this.image.height;
  }
  draw(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number): void {
    coverFit(ctx, this.image, this.width, this.height, x, y, w, h);
  }
  dispose(): void {
    if ('close' in this.image) this.image.close();
  }
}

class FramesSource implements FrameSource {
  readonly animated = true;
  private readonly total: number;
  constructor(private readonly frames: { image: ImageBitmap; until: number }[]) {
    this.total = frames[frames.length - 1].until;
  }
  get width() {
    return this.frames[0].image.width;
  }
  get height() {
    return this.frames[0].image.height;
  }
  draw(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number, t: number): void {
    const at = this.total > 0 ? (t * 1000) % this.total : 0;
    const frame = this.frames.find((candidate) => at < candidate.until) ?? this.frames[0];
    coverFit(ctx, frame.image, this.width, this.height, x, y, w, h);
  }
  dispose(): void {
    this.frames.forEach((frame) => frame.image.close());
  }
}

class VideoSource implements FrameSource {
  readonly animated = true;
  constructor(private readonly video: HTMLVideoElement) {}
  get width() {
    return this.video.videoWidth;
  }
  get height() {
    return this.video.videoHeight;
  }
  draw(ctx: CanvasRenderingContext2D, x: number, y: number, w: number, h: number): void {
    if (this.video.readyState >= 2) coverFit(ctx, this.video, this.width, this.height, x, y, w, h);
  }
  dispose(): void {
    this.video.pause();
    this.video.removeAttribute('src');
    this.video.load();
  }
}

interface DecodedFrame {
  image: VideoFrame;
}
interface ImageDecoderLike {
  tracks: { ready: Promise<void>; selectedTrack: { frameCount: number } | null };
  decode(options: { frameIndex: number }): Promise<DecodedFrame>;
  close(): void;
}
type ImageDecoderCtor = {
  new (init: { data: ArrayBuffer; type: string }): ImageDecoderLike;
  isTypeSupported(type: string): Promise<boolean>;
};

async function decodeFrames(url: string, type: string): Promise<FrameSource | null> {
  const Decoder = (globalThis as { ImageDecoder?: ImageDecoderCtor }).ImageDecoder;
  if (!Decoder || !(await Decoder.isTypeSupported(type))) return null;

  const response = await fetch(url, { mode: 'cors' });
  if (!response.ok) throw new Error(`Could not load ${url}`);
  const decoder = new Decoder({ data: await response.arrayBuffer(), type });
  try {
    await decoder.tracks.ready;
    const count = Math.min(decoder.tracks.selectedTrack?.frameCount ?? 1, MAX_FRAMES);
    const frames: { image: ImageBitmap; until: number }[] = [];
    let until = 0;
    for (let index = 0; index < count; index++) {
      const { image } = await decoder.decode({ frameIndex: index });
      // GIFs often say 0ms per frame and browsers play those at 100ms.
      until += Math.max(20, (image.duration ?? 100_000) / 1000) || 100;
      frames.push({ image: await createImageBitmap(image), until });
      image.close();
    }
    if (frames.length === 1) return new StillSource(frames[0].image);
    return new FramesSource(frames);
  } finally {
    decoder.close();
  }
}

function loadImage(url: string): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const image = new Image();
    image.crossOrigin = 'anonymous';
    image.onload = () => resolve(image);
    image.onerror = () => reject(new Error(`Could not load ${url}`));
    image.src = url;
  });
}

function loadVideo(url: string): Promise<HTMLVideoElement> {
  return new Promise((resolve, reject) => {
    const video = document.createElement('video');
    video.crossOrigin = 'anonymous';
    video.muted = true;
    video.loop = true;
    video.playsInline = true;
    video.autoplay = true;
    video.onloadeddata = () => {
      video.play().catch(() => undefined);
      resolve(video);
    };
    video.onerror = () => reject(new Error(`Could not load ${url}`));
    video.src = url;
  });
}

export async function loadFrameSource(url: string, contentType: string): Promise<FrameSource> {
  if (contentType.startsWith('video/')) {
    return new VideoSource(await loadVideo(url));
  }
  if (contentType === 'image/gif' || contentType === 'image/webp') {
    try {
      const decoded = await decodeFrames(url, contentType);
      if (decoded) return decoded;
    } catch {
      // fall back to the browser's own (first-frame) rendering below
    }
  }
  return new StillSource(await loadImage(url));
}
