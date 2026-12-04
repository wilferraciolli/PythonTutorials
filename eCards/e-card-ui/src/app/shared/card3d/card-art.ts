/**
 * Paints the four faces of a card onto 2D canvases: the front cover, the
 * inside left, the inside right and the back. The 3D scene uses them as
 * textures and the 2D fallback shows them as they are, so both always match.
 *
 * Everything animated takes `t` (seconds) and is drawn procedurally, so
 * templates need no image assets.
 */
import { CardFont, CardPalette } from '../../core/api/models';
import { TRANSLATIONS } from '../../core/i18n/translations';
import { FrameSource } from './media-source';

export const FACE_WIDTH = 768;
export const FACE_HEIGHT = 1075; // 5:7, a standard greeting card

export interface CardDesign {
  palette: CardPalette;
  frontArt: string;
  scene: string;
}

export interface CardText {
  frontText: string;
  insideMessage: string;
  signature: string;
  font: CardFont;
  recipientName?: string | null;
  personalMessage?: string | null;
  senderName?: string | null;
  /** The card's language, for the words painted on it ("Dear …", the back). English if unset. */
  language?: string | null;
}

/** The words painted on the card itself, in the card's language. */
function cardWords(language: string | null | undefined) {
  return (TRANSLATIONS[language as keyof typeof TRANSLATIONS] ?? TRANSLATIONS['en-GB']).card;
}

// Each face is followed by a similar one that has Greek letters (the first
// ones don't); the browser only fetches it when a card has Greek text.
export const FONT_FAMILIES: Record<CardFont, string> = {
  classic: '"Playfair Display", "Noto Serif Display", Georgia, serif',
  script: '"Great Vibes", "Playpen Sans", "Segoe Script", cursive',
  modern: '"Nunito", "Manrope", system-ui, sans-serif',
  playful: '"Mountains of Christmas", "Playpen Sans", "Comic Sans MS", cursive',
};

// Script faces run small at the same size; scale them up to match.
const FONT_SCALE: Record<CardFont, number> = {
  classic: 1,
  script: 1.35,
  modern: 0.95,
  playful: 1.15,
};

type Ctx = CanvasRenderingContext2D;

// --- text --------------------------------------------------------------------

export function wrapText(ctx: Ctx, text: string, maxWidth: number): string[] {
  const lines: string[] = [];
  for (const paragraph of text.split(/\r?\n/)) {
    if (!paragraph.trim()) {
      lines.push('');
      continue;
    }
    let line = '';
    for (const word of paragraph.split(/\s+/)) {
      const candidate = line ? `${line} ${word}` : word;
      if (ctx.measureText(candidate).width <= maxWidth || !line) {
        line = candidate;
      } else {
        lines.push(line);
        line = word;
      }
    }
    lines.push(line);
  }
  return lines;
}

/** Biggest font size (down to `min`) at which `text` fits the box. */
function fitText(
  ctx: Ctx,
  text: string,
  font: CardFont,
  maxWidth: number,
  maxHeight: number,
  start: number,
  min: number,
  weight = '400',
): { size: number; lines: string[]; lineHeight: number } {
  let size = start * FONT_SCALE[font];
  const floor = min * FONT_SCALE[font];
  for (;;) {
    ctx.font = `${weight} ${size}px ${FONT_FAMILIES[font]}`;
    const lines = wrapText(ctx, text, maxWidth);
    const lineHeight = size * 1.25;
    if (lines.length * lineHeight <= maxHeight || size <= floor) {
      return { size, lines, lineHeight };
    }
    size -= 2;
  }
}

function drawLines(ctx: Ctx, lines: string[], x: number, y: number, lineHeight: number): void {
  lines.forEach((line, index) => ctx.fillText(line, x, y + index * lineHeight));
}

// --- shared decoration -------------------------------------------------------

function roundRect(ctx: Ctx, x: number, y: number, w: number, h: number, r: number): void {
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
}

function paper(ctx: Ctx, w: number, h: number, colour: string, shade = 0.08): void {
  ctx.fillStyle = colour;
  ctx.fillRect(0, 0, w, h);
  const gradient = ctx.createRadialGradient(w / 2, h * 0.4, w * 0.1, w / 2, h / 2, h * 0.8);
  gradient.addColorStop(0, 'rgba(255,255,255,0.08)');
  gradient.addColorStop(1, `rgba(0,0,0,${shade})`);
  ctx.fillStyle = gradient;
  ctx.fillRect(0, 0, w, h);
}

function border(ctx: Ctx, w: number, h: number, colour: string): void {
  ctx.save();
  ctx.strokeStyle = colour;
  ctx.lineWidth = 6;
  roundRect(ctx, 28, 28, w - 56, h - 56, 22);
  ctx.stroke();
  ctx.lineWidth = 2;
  ctx.globalAlpha = 0.6;
  roundRect(ctx, 44, 44, w - 88, h - 88, 16);
  ctx.stroke();
  ctx.restore();
}

function snowflake(ctx: Ctx, x: number, y: number, r: number, angle: number): void {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(angle);
  ctx.beginPath();
  for (let arm = 0; arm < 6; arm++) {
    ctx.rotate(Math.PI / 3);
    ctx.moveTo(0, 0);
    ctx.lineTo(0, -r);
    ctx.moveTo(0, -r * 0.55);
    ctx.lineTo(r * 0.22, -r * 0.75);
    ctx.moveTo(0, -r * 0.55);
    ctx.lineTo(-r * 0.22, -r * 0.75);
  }
  ctx.stroke();
  ctx.restore();
}

function glow(ctx: Ctx, x: number, y: number, r: number, colour: string, alpha: number): void {
  const gradient = ctx.createRadialGradient(x, y, 0, x, y, r);
  gradient.addColorStop(0, colour);
  gradient.addColorStop(1, 'rgba(0,0,0,0)');
  ctx.save();
  ctx.globalAlpha = alpha;
  ctx.fillStyle = gradient;
  ctx.beginPath();
  ctx.arc(x, y, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

function star(ctx: Ctx, x: number, y: number, outer: number, inner: number, rotation = 0): void {
  ctx.beginPath();
  for (let i = 0; i < 10; i++) {
    const r = i % 2 ? inner : outer;
    const a = rotation - Math.PI / 2 + (i * Math.PI) / 5;
    ctx.lineTo(x + Math.cos(a) * r, y + Math.sin(a) * r);
  }
  ctx.closePath();
}

const LIGHT_COLOURS = ['#ff4d4d', '#ffd23f', '#4dd2ff', '#7dff7a', '#ff8cf0'];

// --- front art (animated) ----------------------------------------------------

type ArtPainter = (ctx: Ctx, cx: number, cy: number, s: number, t: number, p: CardPalette) => void;

const drawTree: ArtPainter = (ctx, cx, cy, s, t, p) => {
  ctx.fillStyle = '#5b3a1e';
  ctx.fillRect(cx - s * 0.06, cy + s * 0.42, s * 0.12, s * 0.16);
  const tiers = [
    [0.5, -0.05, 0.36],
    [0.4, -0.25, 0.3],
    [0.3, -0.45, 0.24],
  ];
  tiers.forEach(([half, top, height], index) => {
    const g = ctx.createLinearGradient(cx, cy + s * top, cx, cy + s * (top + height + 0.15));
    g.addColorStop(0, index === 2 ? '#3fae5a' : '#2e8b47');
    g.addColorStop(1, '#1d5e30');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.moveTo(cx, cy + s * top);
    ctx.lineTo(cx + s * half, cy + s * (top + height + 0.15));
    ctx.lineTo(cx - s * half, cy + s * (top + height + 0.15));
    ctx.closePath();
    ctx.fill();
  });
  // garland of twinkling lights
  for (let i = 0; i < 22; i++) {
    const row = i % 4;
    const k = Math.floor(i / 4) / 5;
    const y = cy + s * (-0.3 + row * 0.2 + k * 0.05);
    const spread = 0.12 + row * 0.1;
    const x = cx + s * spread * Math.sin(i * 2.4);
    const on = 0.5 + 0.5 * Math.sin(t * 3 + i * 1.7);
    const colour = LIGHT_COLOURS[i % LIGHT_COLOURS.length];
    glow(ctx, x, y, s * 0.06, colour, 0.25 + on * 0.5);
    ctx.fillStyle = colour;
    ctx.beginPath();
    ctx.arc(x, y, s * 0.018, 0, Math.PI * 2);
    ctx.fill();
  }
  const pulse = 1 + 0.08 * Math.sin(t * 2);
  glow(ctx, cx, cy - s * 0.5, s * 0.22 * pulse, p.accent, 0.6);
  ctx.fillStyle = p.accent;
  star(ctx, cx, cy - s * 0.5, s * 0.1 * pulse, s * 0.045 * pulse, t * 0.3);
  ctx.fill();
};

const drawSnowman: ArtPainter = (ctx, cx, cy, s, t, p) => {
  const white = (x: number, y: number, r: number) => {
    const g = ctx.createRadialGradient(x - r * 0.3, y - r * 0.3, r * 0.1, x, y, r);
    g.addColorStop(0, '#ffffff');
    g.addColorStop(1, '#d6e4f0');
    ctx.fillStyle = g;
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fill();
  };
  // waving arm (behind the body)
  const wave = Math.sin(t * 3) * 0.35;
  ctx.save();
  ctx.strokeStyle = '#5b3a1e';
  ctx.lineWidth = s * 0.025;
  ctx.lineCap = 'round';
  ctx.translate(cx + s * 0.18, cy + s * 0.02);
  ctx.rotate(-0.7 + wave);
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(s * 0.32, 0);
  ctx.moveTo(s * 0.24, 0);
  ctx.lineTo(s * 0.3, -s * 0.07);
  ctx.stroke();
  ctx.restore();
  ctx.save();
  ctx.strokeStyle = '#5b3a1e';
  ctx.lineWidth = s * 0.025;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(cx - s * 0.18, cy + s * 0.04);
  ctx.lineTo(cx - s * 0.45, cy + s * 0.2);
  ctx.stroke();
  ctx.restore();

  white(cx, cy + s * 0.38, s * 0.27);
  white(cx, cy + s * 0.02, s * 0.2);
  white(cx, cy - s * 0.28, s * 0.15);
  // scarf
  ctx.fillStyle = p.accent;
  roundRect(ctx, cx - s * 0.17, cy - s * 0.16, s * 0.34, s * 0.07, s * 0.03);
  ctx.fill();
  ctx.fillRect(cx + s * 0.06, cy - s * 0.12, s * 0.07, s * 0.2);
  // hat
  ctx.fillStyle = '#1b1b24';
  ctx.fillRect(cx - s * 0.17, cy - s * 0.43, s * 0.34, s * 0.04);
  ctx.fillRect(cx - s * 0.11, cy - s * 0.62, s * 0.22, s * 0.2);
  ctx.fillStyle = '#c62828';
  ctx.fillRect(cx - s * 0.11, cy - s * 0.48, s * 0.22, s * 0.04);
  // face
  ctx.fillStyle = '#1b1b24';
  const blink = Math.sin(t * 1.3) > 0.97 ? 0.2 : 1;
  for (const dx of [-0.05, 0.05]) {
    ctx.beginPath();
    ctx.ellipse(cx + s * dx, cy - s * 0.31, s * 0.018, s * 0.018 * blink, 0, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = '#ff7b24';
  ctx.beginPath();
  ctx.moveTo(cx, cy - s * 0.27);
  ctx.lineTo(cx + s * 0.13, cy - s * 0.25);
  ctx.lineTo(cx, cy - s * 0.23);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = '#1b1b24';
  for (let i = 0; i < 3; i++) {
    ctx.beginPath();
    ctx.arc(cx, cy - s * 0.02 + i * s * 0.08, s * 0.016, 0, Math.PI * 2);
    ctx.fill();
  }
};

const drawBauble: ArtPainter = (ctx, cx, cy, s, t, p) => {
  const angle = Math.sin(t * 1.4) * 0.22;
  const top = cy - s * 0.62;
  ctx.save();
  ctx.translate(cx, top);
  ctx.rotate(angle);
  ctx.strokeStyle = p.accent;
  ctx.lineWidth = 3;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(0, s * 0.42);
  ctx.stroke();
  ctx.fillStyle = p.accent;
  ctx.fillRect(-s * 0.06, s * 0.4, s * 0.12, s * 0.08);
  const by = s * 0.8;
  const r = s * 0.34;
  const g = ctx.createRadialGradient(-r * 0.35, by - r * 0.4, r * 0.05, 0, by, r);
  g.addColorStop(0, '#ffffff');
  g.addColorStop(0.25, p.accent);
  g.addColorStop(1, '#6b4b00');
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.arc(0, by, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = 'rgba(255,255,255,0.55)';
  ctx.lineWidth = s * 0.02;
  for (const dy of [-0.12, 0.12]) {
    ctx.beginPath();
    ctx.ellipse(0, by + s * dy, r * 0.97, r * 0.18, 0, 0, Math.PI);
    ctx.stroke();
  }
  ctx.restore();
  // sparkles around it
  for (let i = 0; i < 9; i++) {
    const a = i * 0.7 + t * 0.4;
    const d = s * (0.5 + 0.08 * Math.sin(t * 2 + i));
    const x = cx + Math.cos(a) * d;
    const y = cy + s * 0.15 + Math.sin(a) * d * 0.8;
    const twinkle = Math.max(0, Math.sin(t * 4 + i * 2));
    ctx.fillStyle = `rgba(255,255,255,${twinkle})`;
    star(ctx, x, y, s * 0.035 * twinkle + 1, s * 0.01, 0);
    ctx.fill();
  }
};

const drawReindeer: ArtPainter = (ctx, cx, cy, s, t) => {
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(Math.sin(t * 0.9) * 0.05);
  // antlers
  ctx.strokeStyle = '#c8a06a';
  ctx.lineWidth = s * 0.035;
  ctx.lineCap = 'round';
  for (const side of [-1, 1]) {
    ctx.beginPath();
    ctx.moveTo(side * s * 0.1, -s * 0.28);
    ctx.quadraticCurveTo(side * s * 0.3, -s * 0.55, side * s * 0.22, -s * 0.72);
    ctx.moveTo(side * s * 0.2, -s * 0.45);
    ctx.lineTo(side * s * 0.38, -s * 0.52);
    ctx.moveTo(side * s * 0.24, -s * 0.6);
    ctx.lineTo(side * s * 0.12, -s * 0.7);
    ctx.stroke();
  }
  // ears
  ctx.fillStyle = '#8a5a35';
  for (const side of [-1, 1]) {
    ctx.beginPath();
    ctx.ellipse(side * s * 0.26, -s * 0.18, s * 0.11, s * 0.05, side * -0.5, 0, Math.PI * 2);
    ctx.fill();
  }
  // head
  const g = ctx.createLinearGradient(0, -s * 0.3, 0, s * 0.4);
  g.addColorStop(0, '#a26d43');
  g.addColorStop(1, '#7a4d2b');
  ctx.fillStyle = g;
  ctx.beginPath();
  ctx.ellipse(0, 0, s * 0.22, s * 0.32, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#d9b48a';
  ctx.beginPath();
  ctx.ellipse(0, s * 0.18, s * 0.15, s * 0.14, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#1b1b24';
  for (const side of [-1, 1]) {
    ctx.beginPath();
    ctx.arc(side * s * 0.09, -s * 0.06, s * 0.025, 0, Math.PI * 2);
    ctx.fill();
  }
  // the famous nose
  const pulse = 0.6 + 0.4 * Math.sin(t * 3);
  glow(ctx, 0, s * 0.26, s * 0.2, '#ff3b3b', pulse);
  ctx.fillStyle = '#e81f1f';
  ctx.beginPath();
  ctx.arc(0, s * 0.26, s * 0.06, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
};

const drawStar: ArtPainter = (ctx, cx, cy, s, t, p) => {
  const pulse = 1 + 0.06 * Math.sin(t * 2);
  ctx.save();
  ctx.translate(cx, cy - s * 0.1);
  ctx.globalAlpha = 0.35;
  ctx.strokeStyle = p.accent;
  for (let i = 0; i < 16; i++) {
    const a = (i * Math.PI) / 8 + t * 0.15;
    const len = s * (0.55 + 0.12 * Math.sin(t * 2.5 + i));
    ctx.lineWidth = i % 2 ? 2 : 5;
    ctx.beginPath();
    ctx.moveTo(Math.cos(a) * s * 0.28, Math.sin(a) * s * 0.28);
    ctx.lineTo(Math.cos(a) * len, Math.sin(a) * len);
    ctx.stroke();
  }
  ctx.restore();
  glow(ctx, cx, cy - s * 0.1, s * 0.5 * pulse, p.accent, 0.55);
  const g = ctx.createRadialGradient(cx, cy - s * 0.1, 0, cx, cy - s * 0.1, s * 0.3);
  g.addColorStop(0, '#ffffff');
  g.addColorStop(1, p.accent);
  ctx.fillStyle = g;
  star(ctx, cx, cy - s * 0.1, s * 0.3 * pulse, s * 0.13 * pulse, Math.sin(t * 0.5) * 0.1);
  ctx.fill();
};

const drawWreath: ArtPainter = (ctx, cx, cy, s, t, p) => {
  const r = s * 0.42;
  for (let i = 0; i < 36; i++) {
    const a = (i / 36) * Math.PI * 2;
    const x = cx + Math.cos(a) * r;
    const y = cy + Math.sin(a) * r;
    ctx.fillStyle = i % 2 ? '#2d6a4f' : '#1b4332';
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(a + Math.PI / 4);
    ctx.beginPath();
    ctx.ellipse(0, 0, s * 0.11, s * 0.05, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.restore();
  }
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2 + 0.2;
    const x = cx + Math.cos(a) * r * (i % 2 ? 1.08 : 0.92);
    const y = cy + Math.sin(a) * r * (i % 2 ? 1.08 : 0.92);
    const twinkle = 0.6 + 0.4 * Math.sin(t * 3 + i);
    glow(ctx, x, y, s * 0.05, '#ff3b3b', twinkle * 0.5);
    ctx.fillStyle = '#c1121f';
    ctx.beginPath();
    ctx.arc(x, y, s * 0.028, 0, Math.PI * 2);
    ctx.fill();
  }
  // bow
  const sway = Math.sin(t * 1.5) * 0.08;
  ctx.save();
  ctx.translate(cx, cy + r);
  ctx.rotate(sway);
  ctx.fillStyle = '#c1121f';
  for (const side of [-1, 1]) {
    ctx.beginPath();
    ctx.ellipse(side * s * 0.1, 0, s * 0.1, s * 0.06, side * 0.3, 0, Math.PI * 2);
    ctx.fill();
    ctx.beginPath();
    ctx.moveTo(side * s * 0.02, 0);
    ctx.lineTo(side * s * 0.12, s * 0.2);
    ctx.lineTo(side * s * 0.06, s * 0.2);
    ctx.closePath();
    ctx.fill();
  }
  ctx.fillStyle = p.accent;
  ctx.beginPath();
  ctx.arc(0, 0, s * 0.035, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
};

const drawGifts: ArtPainter = (ctx, cx, cy, s, t, p) => {
  const boxes: [number, number, number, number, string][] = [
    [-0.32, 0.18, 0.36, 0.34, '#2a9d8f'],
    [0.08, 0.06, 0.4, 0.46, p.accent],
    [-0.12, -0.2, 0.28, 0.26, '#e9f5ff'],
  ];
  boxes.forEach(([dx, dy, w, h, colour], index) => {
    const bounce = Math.max(0, Math.sin(t * 2.2 + index * 1.3)) * s * 0.04;
    const x = cx + s * dx;
    const y = cy + s * dy;
    ctx.fillStyle = colour;
    ctx.fillRect(x, y, s * w, s * h);
    ctx.fillStyle = 'rgba(0,0,0,0.12)';
    ctx.fillRect(x, y, s * w, s * 0.05);
    ctx.fillStyle = '#c1121f';
    ctx.fillRect(x + s * w * 0.42, y, s * w * 0.16, s * h);
    // lid hops
    ctx.fillStyle = colour;
    ctx.fillRect(x - s * 0.02, y - s * 0.07 - bounce, s * (w + 0.04), s * 0.08);
    ctx.fillStyle = '#c1121f';
    ctx.fillRect(x + s * w * 0.42, y - s * 0.07 - bounce, s * w * 0.16, s * 0.08);
    for (const side of [-1, 1]) {
      ctx.beginPath();
      ctx.ellipse(
        x + s * w * 0.5 + side * s * 0.05,
        y - s * 0.1 - bounce,
        s * 0.05,
        s * 0.03,
        side * 0.4,
        0,
        Math.PI * 2,
      );
      ctx.fill();
    }
  });
  for (let i = 0; i < 10; i++) {
    const a = i * 0.63 + t;
    const x = cx + Math.cos(a) * s * 0.55;
    const y = cy - s * 0.1 + Math.sin(a * 1.3) * s * 0.4;
    ctx.fillStyle = LIGHT_COLOURS[i % LIGHT_COLOURS.length];
    ctx.globalAlpha = 0.5 + 0.5 * Math.sin(t * 5 + i);
    star(ctx, x, y, s * 0.03, s * 0.012);
    ctx.fill();
    ctx.globalAlpha = 1;
  }
};

const drawCabin: ArtPainter = (ctx, cx, cy, s, t, p) => {
  // aurora ribbons
  for (let band = 0; band < 3; band++) {
    ctx.save();
    ctx.globalAlpha = 0.35;
    const g = ctx.createLinearGradient(0, cy - s * 0.8, 0, cy);
    g.addColorStop(0, 'rgba(0,0,0,0)');
    g.addColorStop(0.5, band === 1 ? '#9b5de5' : p.accent);
    g.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = g;
    ctx.beginPath();
    for (let x = -s * 0.7; x <= s * 0.7; x += 8) {
      const y =
        cy - s * (0.55 - band * 0.1) + Math.sin(x / (s * 0.18) + t * (0.8 + band * 0.3)) * s * 0.06;
      if (x === -s * 0.7) ctx.moveTo(cx + x, y);
      else ctx.lineTo(cx + x, y);
    }
    ctx.lineTo(cx + s * 0.7, cy);
    ctx.lineTo(cx - s * 0.7, cy);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }
  // snowy ground
  ctx.fillStyle = '#eef6ff';
  ctx.beginPath();
  ctx.ellipse(cx, cy + s * 0.5, s * 0.75, s * 0.18, 0, Math.PI, 0);
  ctx.fill();
  // cabin
  ctx.fillStyle = '#6b3e26';
  ctx.fillRect(cx - s * 0.28, cy + s * 0.05, s * 0.56, s * 0.36);
  ctx.fillStyle = '#4a2a18';
  ctx.beginPath();
  ctx.moveTo(cx - s * 0.36, cy + s * 0.07);
  ctx.lineTo(cx, cy - s * 0.2);
  ctx.lineTo(cx + s * 0.36, cy + s * 0.07);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = '#ffffff';
  ctx.beginPath();
  ctx.moveTo(cx - s * 0.38, cy + s * 0.07);
  ctx.lineTo(cx, cy - s * 0.23);
  ctx.lineTo(cx + s * 0.38, cy + s * 0.07);
  ctx.lineTo(cx + s * 0.3, cy + s * 0.04);
  ctx.lineTo(cx, cy - s * 0.16);
  ctx.lineTo(cx - s * 0.3, cy + s * 0.04);
  ctx.closePath();
  ctx.fill();
  // chimney + smoke
  ctx.fillStyle = '#4a2a18';
  ctx.fillRect(cx + s * 0.14, cy - s * 0.18, s * 0.08, s * 0.14);
  for (let i = 0; i < 5; i++) {
    const phase = (t * 0.35 + i / 5) % 1;
    ctx.fillStyle = `rgba(230,230,240,${0.5 * (1 - phase)})`;
    ctx.beginPath();
    ctx.arc(
      cx + s * (0.18 + Math.sin(phase * 6) * 0.04),
      cy - s * (0.2 + phase * 0.4),
      s * (0.03 + phase * 0.05),
      0,
      Math.PI * 2,
    );
    ctx.fill();
  }
  // glowing windows
  const flicker = 0.75 + 0.25 * Math.sin(t * 7) * Math.sin(t * 3.1);
  for (const dx of [-0.17, 0.09]) {
    glow(ctx, cx + s * (dx + 0.04), cy + s * 0.2, s * 0.12, '#ffcf70', flicker * 0.6);
    ctx.fillStyle = `rgba(255, 200, 90, ${flicker})`;
    ctx.fillRect(cx + s * dx, cy + s * 0.15, s * 0.08, s * 0.09);
  }
  ctx.fillStyle = '#3a2214';
  ctx.fillRect(cx - s * 0.04, cy + s * 0.24, s * 0.08, s * 0.17);
};

// --- New Year ------------------------------------------------------------------

const BURST_COLOURS = ['#ffcf4a', '#ff5d8f', '#5ce1e6', '#c3f73a', '#ffffff'];

const drawFireworks: ArtPainter = (ctx, cx, cy, s, t, p) => {
  // A city skyline with lit windows, under bursts that bloom and fade in turn.
  const bursts = [
    { x: -0.22, y: -0.32, period: 2.6, offset: 0 },
    { x: 0.24, y: -0.18, period: 2.6, offset: 0.9 },
    { x: 0.02, y: -0.5, period: 2.6, offset: 1.7 },
  ];
  bursts.forEach((burst, index) => {
    const phase = ((t + burst.offset) % burst.period) / burst.period;
    const colour =
      BURST_COLOURS[(index + Math.floor((t + burst.offset) / burst.period)) % BURST_COLOURS.length];
    const bx = cx + s * burst.x;
    const by = cy + s * burst.y;
    if (phase < 0.25) {
      // the rocket climbing
      const climb = phase / 0.25;
      const ry = cy + s * 0.45 - (cy + s * 0.45 - by) * climb;
      ctx.fillStyle = '#fff4d6';
      ctx.beginPath();
      ctx.arc(bx, ry, s * 0.012, 0, Math.PI * 2);
      ctx.fill();
      return;
    }
    const bloom = (phase - 0.25) / 0.75;
    const radius = s * 0.26 * (1 - Math.pow(1 - bloom, 3));
    const alpha = 1 - bloom;
    glow(ctx, bx, by, radius * 1.1, colour, alpha * 0.35);
    ctx.save();
    ctx.globalAlpha = alpha;
    ctx.strokeStyle = colour;
    ctx.fillStyle = colour;
    ctx.lineWidth = s * 0.008;
    ctx.lineCap = 'round';
    for (let ray = 0; ray < 18; ray++) {
      const a = (ray / 18) * Math.PI * 2 + index;
      const drop = bloom * bloom * s * 0.08; // sparks fall as they fade
      const x1 = bx + Math.cos(a) * radius * 0.55;
      const y1 = by + Math.sin(a) * radius * 0.55 + drop * 0.5;
      const x2 = bx + Math.cos(a) * radius;
      const y2 = by + Math.sin(a) * radius + drop;
      ctx.beginPath();
      ctx.moveTo(x1, y1);
      ctx.lineTo(x2, y2);
      ctx.stroke();
      ctx.beginPath();
      ctx.arc(x2, y2, s * 0.01, 0, Math.PI * 2);
      ctx.fill();
    }
    ctx.restore();
  });
  // skyline
  const base = cy + s * 0.55;
  const blocks = [
    [-0.62, 0.22, 0.2],
    [-0.4, 0.38, 0.16],
    [-0.22, 0.28, 0.18],
    [-0.02, 0.46, 0.14],
    [0.14, 0.3, 0.18],
    [0.34, 0.4, 0.15],
    [0.5, 0.24, 0.14],
  ];
  for (const [x, height, width] of blocks) {
    ctx.fillStyle = '#05081c';
    ctx.fillRect(cx + s * x, base - s * height, s * width, s * height);
    for (let wy = 0; wy < height - 0.06; wy += 0.07) {
      for (let wx = 0.03; wx < width - 0.03; wx += 0.05) {
        const lit = Math.sin(x * 50 + wy * 30 + wx * 70) > 0.1;
        if (!lit) continue;
        ctx.fillStyle = `rgba(255, 214, 120, ${0.55 + 0.3 * Math.sin(t * 0.7 + wx * 20 + wy * 9)})`;
        ctx.fillRect(cx + s * (x + wx), base - s * (height - wy - 0.03), s * 0.02, s * 0.025);
      }
    }
  }
};

const drawChampagne: ArtPainter = (ctx, cx, cy, s, t, p) => {
  // Two flutes leaning in to clink, bubbles rising, a sparkle where they touch.
  const clink = Math.max(0, Math.sin(t * 1.6));
  // Upright-ish, leaning in at the clink so the rims just touch.
  const lean = 0.1 + 0.045 * clink;
  const glass = (side: number) => {
    ctx.save();
    ctx.translate(cx + side * s * 0.3, cy + s * 0.5);
    ctx.rotate(-side * lean);
    const top = -s * 0.98;
    const bowlBottom = -s * 0.42;
    // liquid
    ctx.beginPath();
    ctx.moveTo(-s * 0.105, top + s * 0.14);
    ctx.lineTo(s * 0.105, top + s * 0.14);
    ctx.lineTo(s * 0.06, bowlBottom);
    ctx.lineTo(-s * 0.06, bowlBottom);
    ctx.closePath();
    const fill = ctx.createLinearGradient(0, top, 0, bowlBottom);
    fill.addColorStop(0, '#fff1b8');
    fill.addColorStop(1, p.accent);
    ctx.fillStyle = fill;
    ctx.fill();
    // bubbles
    for (let i = 0; i < 9; i++) {
      const phase = (t * 0.6 + i / 9) % 1;
      const bx = Math.sin(i * 3.1 + t) * s * 0.04;
      const by = bowlBottom - phase * (bowlBottom - top - s * 0.16);
      ctx.fillStyle = `rgba(255,255,255,${0.8 * (1 - phase)})`;
      ctx.beginPath();
      ctx.arc(bx, by, s * (0.006 + (i % 3) * 0.003), 0, Math.PI * 2);
      ctx.fill();
    }
    // glass outline, stem and foot
    ctx.strokeStyle = 'rgba(255,255,255,0.85)';
    ctx.lineWidth = s * 0.012;
    ctx.beginPath();
    ctx.moveTo(-s * 0.12, top);
    ctx.lineTo(-s * 0.06, bowlBottom);
    ctx.lineTo(s * 0.06, bowlBottom);
    ctx.lineTo(s * 0.12, top);
    ctx.stroke();
    ctx.beginPath();
    ctx.moveTo(0, bowlBottom);
    ctx.lineTo(0, -s * 0.04);
    ctx.stroke();
    ctx.beginPath();
    ctx.ellipse(0, -s * 0.03, s * 0.1, s * 0.022, 0, 0, Math.PI * 2);
    ctx.stroke();
    ctx.restore();
  };
  glass(-1);
  glass(1);
  // sparkle at the clink
  const sparkle = Math.pow(clink, 6);
  glow(ctx, cx, cy - s * 0.44, s * 0.18, '#ffffff', sparkle * 0.7);
  ctx.fillStyle = `rgba(255,255,255,${sparkle})`;
  star(ctx, cx, cy - s * 0.44, s * 0.08 * sparkle + 1, s * 0.022, t);
  ctx.fill();
  // drifting gold flecks
  for (let i = 0; i < 12; i++) {
    const phase = (t * 0.25 + i / 12) % 1;
    ctx.fillStyle = `rgba(255, 215, 120, ${0.7 * Math.sin(phase * Math.PI)})`;
    ctx.beginPath();
    ctx.arc(
      cx + Math.sin(i * 2.3) * s * 0.55,
      cy + s * 0.5 - phase * s * 1.1,
      s * 0.01,
      0,
      Math.PI * 2,
    );
    ctx.fill();
  }
};

const drawClock: ArtPainter = (ctx, cx, cy, s, t, p) => {
  // A clock counting down the last minutes to midnight, then a flash of confetti.
  const cycle = 6;
  const phase = (t % cycle) / cycle;
  const minutesToGo = 5 * (1 - Math.min(1, phase / 0.75)); // 5 minutes to 12, then holds at 12
  const r = s * 0.4;
  const y = cy - s * 0.05;
  glow(ctx, cx, y, r * 1.5, p.accent, 0.25);
  ctx.fillStyle = '#fbf7ec';
  ctx.beginPath();
  ctx.arc(cx, y, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.lineWidth = s * 0.03;
  ctx.strokeStyle = p.accent;
  ctx.stroke();
  ctx.fillStyle = '#2b2b3a';
  for (let i = 0; i < 12; i++) {
    const a = (i / 12) * Math.PI * 2;
    const long = i % 3 === 0;
    ctx.save();
    ctx.translate(cx + Math.sin(a) * r * 0.82, y - Math.cos(a) * r * 0.82);
    ctx.rotate(a);
    ctx.fillRect(
      -s * (long ? 0.008 : 0.005),
      -s * (long ? 0.04 : 0.025),
      s * (long ? 0.016 : 0.01),
      s * (long ? 0.08 : 0.05),
    );
    ctx.restore();
  }
  const minuteAngle = (-minutesToGo / 60) * Math.PI * 2;
  const hourAngle = minuteAngle / 12;
  const hand = (angle: number, length: number, width: number) => {
    ctx.save();
    ctx.translate(cx, y);
    ctx.rotate(angle);
    ctx.fillStyle = '#1b1b24';
    ctx.beginPath();
    ctx.roundRect(-width / 2, -length, width, length + s * 0.04, width / 2);
    ctx.fill();
    ctx.restore();
  };
  hand(hourAngle, r * 0.5, s * 0.03);
  hand(minuteAngle, r * 0.78, s * 0.02);
  ctx.fillStyle = p.accent;
  ctx.beginPath();
  ctx.arc(cx, y, s * 0.025, 0, Math.PI * 2);
  ctx.fill();
  // midnight!
  if (phase > 0.75) {
    const burst = (phase - 0.75) / 0.25;
    for (let i = 0; i < 28; i++) {
      const a = i * 2.4;
      const d = r * (1.05 + burst * 0.5);
      ctx.save();
      ctx.globalAlpha = 1 - burst;
      ctx.translate(cx + Math.cos(a) * d, y + Math.sin(a) * d + burst * s * 0.1);
      ctx.rotate(a + burst * 6);
      ctx.fillStyle = BURST_COLOURS[i % BURST_COLOURS.length];
      ctx.fillRect(-s * 0.012, -s * 0.006, s * 0.024, s * 0.012);
      ctx.restore();
    }
  }
};

const drawBalloons: ArtPainter = (ctx, cx, cy, s, t, p) => {
  // Bobbing balloons on strings, with confetti tumbling down.
  for (let i = 0; i < 30; i++) {
    const phase = (t * 0.18 + i / 30) % 1;
    const x = cx + Math.sin(i * 7.3) * s * 0.62;
    const y = cy - s * 0.75 + phase * s * 1.5;
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(t * 2 + i);
    ctx.fillStyle = BURST_COLOURS[i % BURST_COLOURS.length];
    ctx.globalAlpha = 0.85;
    ctx.fillRect(-s * 0.012, -s * 0.006, s * 0.024, s * 0.012);
    ctx.restore();
  }
  const balloons: [number, number, string][] = [
    [-0.26, -0.18, '#ff4d6d'],
    [0.02, -0.34, p.accent],
    [0.27, -0.14, '#3ddbd9'],
    [-0.05, -0.02, '#ff8cf0'],
  ];
  balloons.forEach(([dx, dy, colour], index) => {
    const bob = Math.sin(t * 1.4 + index * 1.7) * s * 0.03;
    const sway = Math.sin(t * 0.9 + index) * s * 0.015;
    const x = cx + s * dx + sway;
    const y = cy + s * dy + bob;
    const rx = s * 0.13;
    const ry = s * 0.16;
    // string
    ctx.strokeStyle = 'rgba(255,255,255,0.7)';
    ctx.lineWidth = s * 0.006;
    ctx.beginPath();
    ctx.moveTo(x, y + ry);
    ctx.bezierCurveTo(
      x - s * 0.04,
      y + ry + s * 0.15,
      x + s * 0.04,
      y + ry + s * 0.3,
      cx + s * dx * 0.3,
      cy + s * 0.55,
    );
    ctx.stroke();
    // balloon
    const shade = ctx.createRadialGradient(x - rx * 0.35, y - ry * 0.4, rx * 0.1, x, y, ry);
    shade.addColorStop(0, '#ffffff');
    shade.addColorStop(0.25, colour);
    shade.addColorStop(1, colour);
    ctx.fillStyle = shade;
    ctx.beginPath();
    ctx.ellipse(x, y, rx, ry, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = colour;
    ctx.beginPath();
    ctx.moveTo(x, y + ry - s * 0.005);
    ctx.lineTo(x - s * 0.02, y + ry + s * 0.025);
    ctx.lineTo(x + s * 0.02, y + ry + s * 0.025);
    ctx.closePath();
    ctx.fill();
  });
};

// --- banter (cheeky) artworks ------------------------------------------------

/** A Santa hat whose brim is centred on (x, y), tip flopping to the right. */
function santaHat(ctx: Ctx, x: number, y: number, w: number, tilt: number, t: number): void {
  ctx.save();
  ctx.translate(x, y);
  ctx.rotate(tilt);
  const flop = Math.sin(t * 2) * 0.05;
  ctx.fillStyle = '#d62839';
  ctx.beginPath();
  ctx.moveTo(-w * 0.45, 0);
  ctx.quadraticCurveTo(-w * 0.2, -w * 0.9, w * 0.25, -w * 0.75);
  ctx.quadraticCurveTo(w * (0.55 + flop), -w * 0.6, w * (0.6 + flop), -w * 0.3);
  ctx.quadraticCurveTo(w * 0.3, -w * 0.45, w * 0.45, 0);
  ctx.closePath();
  ctx.fill();
  ctx.fillStyle = '#ffffff';
  roundRect(ctx, -w * 0.52, -w * 0.08, w * 1.04, w * 0.2, w * 0.1);
  ctx.fill();
  ctx.beginPath();
  ctx.arc(w * (0.6 + flop), -w * 0.3, w * 0.11, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
}

const drawGrumpyCloud: ArtPainter = (ctx, cx, cy, s, t, p) => {
  const y0 = cy - s * 0.1 + Math.sin(t * 1.2) * s * 0.02;
  // It rains only on itself.
  ctx.save();
  ctx.strokeStyle = '#9cc8ff';
  ctx.lineWidth = s * 0.014;
  ctx.lineCap = 'round';
  for (let i = 0; i < 12; i++) {
    const x = cx + (i / 11 - 0.5) * s * 0.62;
    const fall = (t * 0.9 + i * 0.37) % 1;
    const y = y0 + s * 0.22 + fall * s * 0.6;
    ctx.globalAlpha = 1 - fall;
    ctx.beginPath();
    ctx.moveTo(x, y);
    ctx.lineTo(x - s * 0.015, y + s * 0.06);
    ctx.stroke();
  }
  ctx.restore();
  // A grumble of lightning every few seconds.
  if (t % 4 < 0.18) {
    ctx.save();
    ctx.fillStyle = p.accent === '#e23b3b' ? '#ffd23f' : p.accent;
    ctx.beginPath();
    ctx.moveTo(cx + s * 0.08, y0 + s * 0.2);
    ctx.lineTo(cx - s * 0.02, y0 + s * 0.42);
    ctx.lineTo(cx + s * 0.05, y0 + s * 0.42);
    ctx.lineTo(cx - s * 0.04, y0 + s * 0.65);
    ctx.lineTo(cx + s * 0.14, y0 + s * 0.36);
    ctx.lineTo(cx + s * 0.07, y0 + s * 0.36);
    ctx.closePath();
    ctx.fill();
    ctx.restore();
  }
  // The cloud.
  const body = ctx.createLinearGradient(cx, y0 - s * 0.3, cx, y0 + s * 0.3);
  body.addColorStop(0, '#a7b0c0');
  body.addColorStop(1, '#5f6879');
  ctx.fillStyle = body;
  const puffs: [number, number, number][] = [
    [-0.3, 0.06, 0.17],
    [-0.12, -0.08, 0.23],
    [0.13, -0.06, 0.21],
    [0.31, 0.07, 0.16],
    [0, 0.1, 0.22],
  ];
  ctx.beginPath();
  for (const [dx, dy, r] of puffs) {
    ctx.moveTo(cx + s * (dx + r), y0 + s * dy);
    ctx.arc(cx + s * dx, y0 + s * dy, s * r, 0, Math.PI * 2);
  }
  ctx.fill();
  santaHat(ctx, cx - s * 0.1, y0 - s * 0.27, s * 0.3, -0.25, t);
  // The face: furrowed brows, eyes that roll now and then, a frown.
  const roll = Math.sin(t * 0.8) > 0.7 ? -s * 0.022 : 0;
  for (const side of [-1, 1]) {
    const ex = cx + side * s * 0.1;
    const ey = y0 + s * 0.04;
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.ellipse(ex, ey, s * 0.05, s * 0.042, 0, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#1b1b24';
    ctx.beginPath();
    ctx.arc(ex - side * s * 0.01, ey + s * 0.012 + roll, s * 0.02, 0, Math.PI * 2);
    ctx.fill();
    ctx.strokeStyle = '#1b1b24';
    ctx.lineWidth = s * 0.022;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.moveTo(ex + side * s * 0.07, ey - s * 0.075);
    ctx.lineTo(ex - side * s * 0.04, ey - s * 0.035);
    ctx.stroke();
  }
  ctx.strokeStyle = '#1b1b24';
  ctx.lineWidth = s * 0.02;
  ctx.beginPath();
  ctx.arc(cx, y0 + s * 0.2, s * 0.07, Math.PI * 1.2, Math.PI * 1.8);
  ctx.stroke();
};

const drawRaccoon: ArtPainter = (ctx, cx, cy, s, t, p) => {
  const sway = Math.sin(t * 1.6) * 0.05;
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(sway);
  // The stolen present, held up under the chin.
  ctx.fillStyle = p.accent;
  roundRect(ctx, -s * 0.2, s * 0.22, s * 0.4, s * 0.3, s * 0.03);
  ctx.fill();
  ctx.fillStyle = '#d62839';
  ctx.fillRect(-s * 0.03, s * 0.22, s * 0.06, s * 0.3);
  ctx.fillRect(-s * 0.2, s * 0.34, s * 0.4, s * 0.06);
  ctx.beginPath();
  ctx.ellipse(-s * 0.06, s * 0.2, s * 0.06, s * 0.03, -0.5, 0, Math.PI * 2);
  ctx.ellipse(s * 0.06, s * 0.2, s * 0.06, s * 0.03, 0.5, 0, Math.PI * 2);
  ctx.fill();
  // Ears.
  for (const side of [-1, 1]) {
    ctx.fillStyle = '#6f6a73';
    ctx.beginPath();
    ctx.ellipse(side * s * 0.24, -s * 0.2, s * 0.09, s * 0.11, side * 0.4, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#3a363d';
    ctx.beginPath();
    ctx.ellipse(side * s * 0.24, -s * 0.19, s * 0.05, s * 0.065, side * 0.4, 0, Math.PI * 2);
    ctx.fill();
  }
  // Head and white muzzle.
  ctx.fillStyle = '#8b8590';
  ctx.beginPath();
  ctx.ellipse(0, 0, s * 0.3, s * 0.24, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#f4f1ec';
  ctx.beginPath();
  ctx.ellipse(0, s * 0.1, s * 0.17, s * 0.12, 0, 0, Math.PI * 2);
  ctx.fill();
  // The bandit mask.
  ctx.fillStyle = '#2b2830';
  for (const side of [-1, 1]) {
    ctx.beginPath();
    ctx.ellipse(side * s * 0.12, -s * 0.02, s * 0.12, s * 0.07, side * -0.25, 0, Math.PI * 2);
    ctx.fill();
  }
  // Eyes: the right one winks.
  const wink = (t % 3.2) < 0.35;
  ctx.fillStyle = '#ffffff';
  ctx.beginPath();
  ctx.arc(-s * 0.12, -s * 0.02, s * 0.035, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = '#1b1b24';
  ctx.beginPath();
  ctx.arc(-s * 0.115, -s * 0.015, s * 0.018, 0, Math.PI * 2);
  ctx.fill();
  if (wink) {
    ctx.strokeStyle = '#ffffff';
    ctx.lineWidth = s * 0.014;
    ctx.lineCap = 'round';
    ctx.beginPath();
    ctx.arc(s * 0.12, -s * 0.03, s * 0.03, Math.PI * 0.15, Math.PI * 0.85);
    ctx.stroke();
  } else {
    ctx.fillStyle = '#ffffff';
    ctx.beginPath();
    ctx.arc(s * 0.12, -s * 0.02, s * 0.035, 0, Math.PI * 2);
    ctx.fill();
    ctx.fillStyle = '#1b1b24';
    ctx.beginPath();
    ctx.arc(s * 0.125, -s * 0.015, s * 0.018, 0, Math.PI * 2);
    ctx.fill();
  }
  // Nose and a smug grin.
  ctx.fillStyle = '#1b1b24';
  ctx.beginPath();
  ctx.ellipse(0, s * 0.06, s * 0.035, s * 0.025, 0, 0, Math.PI * 2);
  ctx.fill();
  ctx.strokeStyle = '#1b1b24';
  ctx.lineWidth = s * 0.014;
  ctx.beginPath();
  ctx.moveTo(-s * 0.07, s * 0.12);
  ctx.quadraticCurveTo(s * 0.02, s * 0.19, s * 0.09, s * 0.1);
  ctx.stroke();
  // Paws on the present.
  ctx.fillStyle = '#4a4650';
  for (const side of [-1, 1]) {
    ctx.beginPath();
    ctx.ellipse(side * s * 0.19, s * 0.3, s * 0.05, s * 0.04, 0, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.restore();
  santaHat(ctx, cx + s * 0.04, cy - s * 0.2, s * 0.34, 0.3 + sway, t);
};

const drawNaughtyList: ArtPainter = (ctx, cx, cy, s, t) => {
  const top = cy - s * 0.5;
  const bottom = cy + s * 0.5;
  const half = s * 0.3;
  // Parchment, with rolled ends.
  ctx.fillStyle = '#f6ecd2';
  ctx.fillRect(cx - half, top, half * 2, bottom - top);
  for (const y of [top, bottom]) {
    const roll = ctx.createLinearGradient(cx, y - s * 0.04, cx, y + s * 0.04);
    roll.addColorStop(0, '#d9c79c');
    roll.addColorStop(0.5, '#fff6dc');
    roll.addColorStop(1, '#c9b384');
    ctx.fillStyle = roll;
    roundRect(ctx, cx - half - s * 0.03, y - s * 0.04, half * 2 + s * 0.06, s * 0.08, s * 0.04);
    ctx.fill();
  }
  // Names (as scribbles) with ticks or crosses.
  const rows = 9;
  const circled = 5;
  for (let i = 0; i < rows; i++) {
    const y = top + s * 0.1 + i * s * 0.09;
    const len = 0.28 + ((i * 37) % 10) / 40;
    ctx.fillStyle = 'rgba(60,40,20,0.45)';
    roundRect(ctx, cx - half + s * 0.13, y - s * 0.012, s * len, s * 0.024, s * 0.012);
    ctx.fill();
    ctx.strokeStyle = i % 3 === 1 ? '#c0392b' : '#2e8b47';
    ctx.lineWidth = s * 0.014;
    ctx.lineCap = 'round';
    ctx.beginPath();
    if (i % 3 === 1) {
      ctx.moveTo(cx - half + s * 0.04, y - s * 0.02);
      ctx.lineTo(cx - half + s * 0.08, y + s * 0.02);
      ctx.moveTo(cx - half + s * 0.08, y - s * 0.02);
      ctx.lineTo(cx - half + s * 0.04, y + s * 0.02);
    } else {
      ctx.moveTo(cx - half + s * 0.035, y);
      ctx.lineTo(cx - half + s * 0.055, y + s * 0.02);
      ctx.lineTo(cx - half + s * 0.09, y - s * 0.025);
    }
    ctx.stroke();
  }
  // One name, circled again and again.
  const cyc = top + s * 0.1 + circled * s * 0.09;
  const progress = Math.min(1, (t % 3) / 1.2);
  ctx.strokeStyle = '#d62839';
  ctx.lineWidth = s * 0.016;
  ctx.beginPath();
  ctx.ellipse(cx + s * 0.02, cyc, s * 0.27, s * 0.05, -0.04, -Math.PI / 2, -Math.PI / 2 + progress * Math.PI * 2.1);
  ctx.stroke();
  // The stamp: thumps down every few seconds.
  const since = t % 3;
  const scale = since < 0.25 ? 1.6 - since * 2.4 : 1;
  ctx.save();
  ctx.translate(cx + s * 0.16, cy + s * 0.3);
  ctx.rotate(-0.3);
  ctx.scale(scale, scale);
  ctx.globalAlpha = 0.85;
  ctx.strokeStyle = '#c0392b';
  ctx.lineWidth = s * 0.03;
  ctx.beginPath();
  ctx.arc(0, 0, s * 0.13, 0, Math.PI * 2);
  ctx.stroke();
  ctx.lineWidth = s * 0.04;
  ctx.lineCap = 'round';
  ctx.beginPath();
  ctx.moveTo(-s * 0.06, -s * 0.06);
  ctx.lineTo(s * 0.06, s * 0.06);
  ctx.moveTo(s * 0.06, -s * 0.06);
  ctx.lineTo(-s * 0.06, s * 0.06);
  ctx.stroke();
  ctx.restore();
};

const drawSocks: ArtPainter = (ctx, cx, cy, s, t, p) => {
  const lineY = cy - s * 0.42;
  ctx.strokeStyle = 'rgba(255,255,255,0.75)';
  ctx.lineWidth = s * 0.01;
  ctx.beginPath();
  ctx.moveTo(cx - s * 0.7, lineY - s * 0.05);
  ctx.quadraticCurveTo(cx, lineY + s * 0.06, cx + s * 0.7, lineY - s * 0.05);
  ctx.stroke();
  const sock = (x: number, phase: number, stripe: string, mirror: number) => {
    ctx.save();
    ctx.translate(x, lineY + s * 0.02);
    ctx.rotate(Math.sin(t * 1.5 + phase) * 0.12);
    ctx.scale(mirror, 1);
    const path = new Path2D();
    path.moveTo(-s * 0.1, 0);
    path.lineTo(s * 0.1, 0);
    path.lineTo(s * 0.1, s * 0.5);
    path.quadraticCurveTo(s * 0.1, s * 0.62, s * 0.22, s * 0.64);
    path.lineTo(s * 0.3, s * 0.66);
    path.quadraticCurveTo(s * 0.4, s * 0.72, s * 0.32, s * 0.8);
    path.lineTo(s * 0.02, s * 0.8);
    path.quadraticCurveTo(-s * 0.12, s * 0.78, -s * 0.1, s * 0.6);
    path.closePath();
    ctx.fillStyle = '#ffffff';
    ctx.fill(path);
    ctx.save();
    ctx.clip(path);
    ctx.fillStyle = stripe;
    for (let i = 0; i < 9; i++) ctx.fillRect(-s * 0.2, s * (0.04 + i * 0.1), s * 0.7, s * 0.05);
    ctx.fillStyle = '#d62839';
    ctx.fillRect(-s * 0.2, 0, s * 0.7, s * 0.06);
    ctx.fillRect(s * 0.22, s * 0.6, s * 0.2, s * 0.22);
    ctx.restore();
    // the peg
    ctx.fillStyle = '#c99a5b';
    roundRect(ctx, -s * 0.025, -s * 0.06, s * 0.05, s * 0.12, s * 0.015);
    ctx.fill();
    ctx.restore();
  };
  sock(cx - s * 0.22, 0, p.accent, 1);
  sock(cx + s * 0.22, 1.3, '#3ddbd9', -1);
  // A gift tag on the right sock, fluttering.
  ctx.save();
  ctx.translate(cx + s * 0.3, lineY + s * 0.2);
  ctx.rotate(Math.sin(t * 2.6) * 0.25);
  ctx.strokeStyle = 'rgba(255,255,255,0.8)';
  ctx.lineWidth = s * 0.006;
  ctx.beginPath();
  ctx.moveTo(0, 0);
  ctx.lineTo(s * 0.12, s * 0.12);
  ctx.stroke();
  ctx.fillStyle = '#fdf3d7';
  ctx.translate(s * 0.12, s * 0.12);
  ctx.rotate(0.5);
  roundRect(ctx, 0, -s * 0.04, s * 0.16, s * 0.08, s * 0.015);
  ctx.fill();
  ctx.fillStyle = '#d62839';
  ctx.beginPath();
  ctx.arc(s * 0.08, 0, s * 0.02, 0, Math.PI * 2); // a heart-ish dot, no words
  ctx.fill();
  ctx.restore();
};

const drawResolutions: ArtPainter = (ctx, cx, cy, s, t, p) => {
  const w = s * 0.62;
  const h = s * 0.95;
  const x0 = cx - w / 2;
  const y0 = cy - h / 2;
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(-0.04);
  ctx.translate(-cx, -cy);
  ctx.fillStyle = 'rgba(0,0,0,0.25)';
  roundRect(ctx, x0 + s * 0.02, y0 + s * 0.03, w, h, s * 0.03);
  ctx.fill();
  ctx.fillStyle = '#fffdf6';
  roundRect(ctx, x0, y0, w, h, s * 0.03);
  ctx.fill();
  // spiral binding
  ctx.strokeStyle = '#7a8591';
  ctx.lineWidth = s * 0.012;
  for (let i = 0; i < 7; i++) {
    const x = x0 + s * 0.06 + i * (w - s * 0.12) / 6;
    ctx.beginPath();
    ctx.arc(x, y0, s * 0.025, Math.PI * 0.9, Math.PI * 2.1);
    ctx.stroke();
  }
  // A heading, then five resolutions.
  ctx.fillStyle = p.accent;
  roundRect(ctx, x0 + s * 0.08, y0 + s * 0.08, w * 0.55, s * 0.05, s * 0.02);
  ctx.fill();
  const rows = 5;
  const cycle = 7;
  const done = ((t % cycle) / cycle) * (rows + 1.2);
  let pencil = { x: x0 + w * 0.8, y: y0 + h * 0.85 };
  for (let i = 0; i < rows; i++) {
    const y = y0 + s * 0.24 + i * s * 0.14;
    ctx.strokeStyle = '#a3adb8';
    ctx.lineWidth = s * 0.008;
    ctx.strokeRect(x0 + s * 0.07, y - s * 0.025, s * 0.05, s * 0.05);
    ctx.fillStyle = 'rgba(30,50,70,0.5)';
    const len = w * (0.5 + ((i * 29) % 7) / 30);
    roundRect(ctx, x0 + s * 0.16, y - s * 0.012, len, s * 0.024, s * 0.012);
    ctx.fill();
    const k = Math.max(0, Math.min(1, done - i));
    if (k > 0) {
      const endX = x0 + s * 0.13 + (len + s * 0.06) * k;
      ctx.strokeStyle = '#d62839';
      ctx.lineWidth = s * 0.016;
      ctx.lineCap = 'round';
      ctx.beginPath();
      ctx.moveTo(x0 + s * 0.13, y + s * 0.004);
      ctx.lineTo(endX, y - s * 0.006);
      ctx.stroke();
      if (k < 1) pencil = { x: endX, y };
    }
  }
  ctx.restore();
  // the pencil doing the damage
  ctx.save();
  ctx.translate(pencil.x, pencil.y);
  ctx.rotate(-0.9);
  ctx.fillStyle = '#ffc93c';
  ctx.fillRect(0, -s * 0.02, s * 0.22, s * 0.04);
  ctx.fillStyle = '#f4a6a6';
  ctx.fillRect(s * 0.22, -s * 0.02, s * 0.04, s * 0.04);
  ctx.fillStyle = '#f1d3a1';
  ctx.beginPath();
  ctx.moveTo(0, -s * 0.02);
  ctx.lineTo(-s * 0.05, 0);
  ctx.lineTo(0, s * 0.02);
  ctx.closePath();
  ctx.fill();
  ctx.restore();
};

const drawSleepyMoon: ArtPainter = (ctx, cx, cy, s, t, p) => {
  // A few lazy bits of confetti.
  for (let i = 0; i < 12; i++) {
    const phase = (t * 0.07 + i / 12) % 1;
    const x = cx + Math.sin(i * 5.1) * s * 0.6;
    const y = cy - s * 0.7 + phase * s * 1.4;
    ctx.save();
    ctx.translate(x, y);
    ctx.rotate(t + i);
    ctx.globalAlpha = 0.7;
    ctx.fillStyle = BURST_COLOURS[i % BURST_COLOURS.length];
    ctx.fillRect(-s * 0.012, -s * 0.006, s * 0.024, s * 0.012);
    ctx.restore();
  }
  const breathe = 1 + Math.sin(t * 1.1) * 0.015;
  const r = s * 0.34 * breathe;
  const mx = cx;
  const my = cy + s * 0.05;
  glow(ctx, mx, my, r * 1.5, '#fff3b0', 0.35);
  const face = ctx.createRadialGradient(mx - r * 0.3, my - r * 0.3, r * 0.1, mx, my, r);
  face.addColorStop(0, '#fffbe0');
  face.addColorStop(1, '#f3d97a');
  ctx.fillStyle = face;
  ctx.beginPath();
  ctx.arc(mx, my, r, 0, Math.PI * 2);
  ctx.fill();
  ctx.fillStyle = 'rgba(200,165,70,0.25)';
  for (const [dx, dy, cr] of [[-0.45, 0.35, 0.12], [0.5, -0.2, 0.09], [0.2, 0.55, 0.07]] as const) {
    ctx.beginPath();
    ctx.arc(mx + r * dx, my + r * dy, r * cr, 0, Math.PI * 2);
    ctx.fill();
  }
  // Closed eyes, rosy cheeks, a little snoring mouth.
  ctx.strokeStyle = '#6b4f1d';
  ctx.lineWidth = s * 0.016;
  ctx.lineCap = 'round';
  for (const side of [-1, 1]) {
    ctx.beginPath();
    ctx.arc(mx + side * r * 0.35, my - r * 0.05, r * 0.14, Math.PI * 0.15, Math.PI * 0.85);
    ctx.stroke();
    ctx.fillStyle = 'rgba(255,120,140,0.35)';
    ctx.beginPath();
    ctx.ellipse(mx + side * r * 0.55, my + r * 0.2, r * 0.12, r * 0.07, 0, 0, Math.PI * 2);
    ctx.fill();
  }
  ctx.fillStyle = '#6b4f1d';
  ctx.beginPath();
  ctx.ellipse(mx, my + r * 0.35, r * 0.07, r * (0.05 + 0.03 * Math.sin(t * 1.1)), 0, 0, Math.PI * 2);
  ctx.fill();
  // A party hat, slipping.
  ctx.save();
  ctx.translate(mx + r * 0.35, my - r * 0.78);
  ctx.rotate(0.45 + Math.sin(t * 0.6) * 0.04);
  ctx.fillStyle = p.accent;
  ctx.beginPath();
  ctx.moveTo(-r * 0.3, 0);
  ctx.lineTo(0, -r * 0.75);
  ctx.lineTo(r * 0.3, 0);
  ctx.closePath();
  ctx.fill();
  ctx.save();
  ctx.clip();
  ctx.fillStyle = 'rgba(255,255,255,0.55)';
  for (let i = 0; i < 4; i++) ctx.fillRect(-r * 0.4, -r * (0.12 + i * 0.18), r * 0.8, r * 0.06);
  ctx.restore();
  ctx.fillStyle = '#ffd23f';
  ctx.beginPath();
  ctx.arc(0, -r * 0.78, r * 0.08, 0, Math.PI * 2);
  ctx.fill();
  ctx.restore();
  // Zzz drifting up.
  ctx.save();
  ctx.fillStyle = '#ffffff';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  for (let i = 0; i < 3; i++) {
    const k = (t * 0.35 + i / 3) % 1;
    ctx.globalAlpha = Math.sin(k * Math.PI);
    ctx.font = `700 ${Math.round(s * (0.06 + k * 0.08))}px sans-serif`;
    ctx.fillText('Z', mx - r * 0.9 - k * s * 0.15, my - r * 0.4 - k * s * 0.45);
  }
  ctx.restore();
};

/** The same painter, drawn larger (the banter artworks are compact by design). */
const larger =
  (paint: ArtPainter, k: number): ArtPainter =>
  (ctx, cx, cy, s, t, p) =>
    paint(ctx, cx, cy, s * k, t, p);

const ART: Record<string, ArtPainter> = {
  tree: drawTree,
  snowman: drawSnowman,
  bauble: drawBauble,
  reindeer: drawReindeer,
  star: drawStar,
  wreath: drawWreath,
  gift: drawGifts,
  cabin: drawCabin,
  fireworks: drawFireworks,
  champagne: drawChampagne,
  clock: drawClock,
  balloons: drawBalloons,
  grumpy_cloud: larger(drawGrumpyCloud, 1.4),
  raccoon: larger(drawRaccoon, 1.45),
  naughty_list: larger(drawNaughtyList, 1.2),
  socks: larger(drawSocks, 1.1),
  resolutions: larger(drawResolutions, 1.25),
  sleepy_moon: larger(drawSleepyMoon, 1.35),
};

export const FRONT_ART_KEYS = Object.keys(ART);

// --- faces -------------------------------------------------------------------

/** Draw `source` cover-fitted into a rounded frame. */
function framedMedia(
  ctx: Ctx,
  source: FrameSource,
  x: number,
  y: number,
  w: number,
  h: number,
  t: number,
  frame: string,
): void {
  ctx.save();
  ctx.fillStyle = 'rgba(0,0,0,0.25)';
  roundRect(ctx, x + 6, y + 10, w, h, 18);
  ctx.fill();
  roundRect(ctx, x, y, w, h, 18);
  ctx.clip();
  ctx.fillStyle = '#111';
  ctx.fillRect(x, y, w, h);
  source.draw(ctx, x, y, w, h, t);
  ctx.restore();
  ctx.save();
  ctx.strokeStyle = frame;
  ctx.lineWidth = 8;
  roundRect(ctx, x, y, w, h, 18);
  ctx.stroke();
  ctx.restore();
}

export function paintFront(
  ctx: Ctx,
  design: CardDesign,
  text: CardText,
  t: number,
  media: FrameSource | null,
): void {
  const w = FACE_WIDTH;
  const h = FACE_HEIGHT;
  const p = design.palette;
  paper(ctx, w, h, p.cover, 0.22);

  // falling flakes printed on the cover
  ctx.save();
  ctx.strokeStyle = p.coverText;
  ctx.globalAlpha = 0.18;
  ctx.lineWidth = 2;
  for (let i = 0; i < 14; i++) {
    const x = ((i * 137) % (w - 80)) + 40;
    const y = (((i * 211) % h) + t * 24 * (1 + (i % 3) * 0.3)) % h;
    snowflake(ctx, x, y, 10 + (i % 4) * 5, t * 0.3 + i);
  }
  ctx.restore();

  border(ctx, w, h, p.accent);

  if (media) {
    framedMedia(ctx, media, 90, 100, w - 180, h * 0.56, t, p.accent);
  } else {
    (ART[design.frontArt] ?? drawTree)(ctx, w / 2, h * 0.4, w * 0.48, t, p);
  }

  if (text.frontText.trim()) {
    const box = { x: 70, y: h * 0.74, w: w - 140, h: h * 0.19 };
    const fitted = fitText(ctx, text.frontText, text.font, box.w, box.h, 92, 40, '700');
    ctx.fillStyle = p.coverText;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.shadowColor = 'rgba(0,0,0,0.35)';
    ctx.shadowBlur = 12;
    const blockHeight = fitted.lines.length * fitted.lineHeight;
    drawLines(
      ctx,
      fitted.lines,
      w / 2,
      box.y + (box.h - blockHeight) / 2 + fitted.lineHeight / 2,
      fitted.lineHeight,
    );
    ctx.shadowBlur = 0;
  }
}

export function paintInsideLeft(
  ctx: Ctx,
  design: CardDesign,
  text: CardText,
  t: number,
  media: FrameSource | null,
): void {
  const w = FACE_WIDTH;
  const h = FACE_HEIGHT;
  const p = design.palette;
  paper(ctx, w, h, p.inside, 0.06);

  ctx.save();
  ctx.strokeStyle = p.accent;
  ctx.globalAlpha = 0.35;
  ctx.lineWidth = 3;
  for (let i = 0; i < 9; i++) {
    const x = 90 + ((i * 173) % (w - 180));
    const y = 110 + ((i * 251) % (h - 220));
    snowflake(ctx, x, y, 18 + (i % 3) * 10, t * 0.2 * (i % 2 ? 1 : -1) + i);
  }
  ctx.restore();

  if (media) {
    framedMedia(ctx, media, 80, 120, w - 160, h * 0.55, t, p.accent);
  }

  if (text.personalMessage?.trim()) {
    // a little note pinned to the card, in the sender's words for this person
    const maxH = media ? h * 0.24 : h * 0.4;
    const fitted = fitText(ctx, text.personalMessage, text.font, w * 0.62, maxH - 60, 38, 20);
    // The note is only as tall as its words need.
    const noteH = Math.min(maxH, fitted.lines.length * fitted.lineHeight + 70);
    const top = media ? h * 0.7 : h * 0.3 + (maxH - noteH) / 2;
    ctx.save();
    ctx.translate(w / 2, top + noteH / 2);
    ctx.rotate(-0.03);
    ctx.fillStyle = '#fffdf5';
    ctx.shadowColor = 'rgba(0,0,0,0.2)';
    ctx.shadowBlur = 18;
    ctx.fillRect(-w * 0.36, -noteH / 2, w * 0.72, noteH);
    ctx.shadowBlur = 0;
    ctx.fillStyle = p.accent;
    ctx.fillRect(-30, -noteH / 2 - 14, 60, 26);
    ctx.font = `400 ${fitted.size}px ${FONT_FAMILIES[text.font]}`;
    ctx.fillStyle = p.insideText;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'top';
    drawLines(ctx, fitted.lines, 0, -noteH / 2 + 30, fitted.lineHeight);
    ctx.restore();
  } else if (!media) {
    (ART[design.frontArt] ?? drawStar)(ctx, w / 2, h * 0.5, w * 0.3, t, p);
  }
}

export function paintInsideRight(ctx: Ctx, design: CardDesign, text: CardText): void {
  const w = FACE_WIDTH;
  const h = FACE_HEIGHT;
  const p = design.palette;
  paper(ctx, w, h, p.inside, 0.06);
  ctx.save();
  ctx.strokeStyle = p.accent;
  ctx.globalAlpha = 0.5;
  ctx.lineWidth = 3;
  roundRect(ctx, 40, 40, w - 80, h - 80, 18);
  ctx.stroke();
  ctx.restore();

  ctx.fillStyle = p.insideText;
  ctx.textAlign = 'left';
  ctx.textBaseline = 'top';
  let y = 120;
  if (text.recipientName?.trim()) {
    ctx.font = `400 ${56 * FONT_SCALE[text.font]}px ${FONT_FAMILIES[text.font]}`;
    ctx.fillText(cardWords(text.language).dear.replace('{{ name }}', text.recipientName), 90, y);
    y += 110;
  }
  const signatureSpace = text.signature.trim() ? 180 : 60;
  const fitted = fitText(
    ctx,
    text.insideMessage,
    text.font,
    w - 180,
    h - y - signatureSpace - 60,
    54,
    24,
  );
  drawLines(ctx, fitted.lines, 90, y, fitted.lineHeight);

  if (text.signature.trim()) {
    const sig = fitText(ctx, text.signature, text.font, w - 220, 120, 58, 30);
    ctx.textAlign = 'right';
    ctx.textBaseline = 'bottom';
    drawLines(
      ctx,
      sig.lines,
      w - 90,
      h - 110 - (sig.lines.length - 1) * sig.lineHeight,
      sig.lineHeight,
    );
  }
}

export function paintBack(ctx: Ctx, design: CardDesign, language?: string | null): void {
  const w = FACE_WIDTH;
  const h = FACE_HEIGHT;
  const p = design.palette;
  paper(ctx, w, h, p.inside, 0.1);
  ctx.fillStyle = p.cover;
  star(ctx, w / 2, h * 0.82, 26, 11);
  ctx.fill();
  ctx.fillStyle = p.insideText;
  ctx.globalAlpha = 0.7;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.font = `600 30px ${FONT_FAMILIES.modern}`;
  ctx.fillText('eCards', w / 2, h * 0.88);
  ctx.font = `400 20px ${FONT_FAMILIES.modern}`;
  ctx.fillText(cardWords(language).back, w / 2, h * 0.915);
  ctx.globalAlpha = 1;
}

/** Make sure the card's web fonts are ready before painting text with them. */
export async function loadCardFonts(): Promise<void> {
  if (!('fonts' in document)) return;
  await Promise.allSettled(
    // Loading with Latin and Greek sample text fetches the Greek fallbacks too.
    Object.values(FONT_FAMILIES).map((family) => document.fonts.load(`400 48px ${family}`, 'Aa Ωω')),
  );
}
