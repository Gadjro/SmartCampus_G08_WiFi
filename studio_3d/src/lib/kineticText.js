import { clamp, easeOutExpo, stagger } from './ease.js';
import { PALETTE } from './motionPrimitives.js';

export function drawKineticTitle(ctx, text, x, y, localTime, opts = {}) {
  const {
    font = '800 22px "Plus Jakarta Sans", Inter, sans-serif',
    color = PALETTE.slate,
    maxWidth = 520,
    lineHeight = 28,
    startTime = 0,
  } = opts;

  ctx.save();
  ctx.font = font;
  ctx.textBaseline = 'top';
  ctx.textAlign = 'left';

  const words = text.split(' ');
  const lines = [];
  let current = '';
  for (const word of words) {
    const test = current ? `${current} ${word}` : word;
    if (ctx.measureText(test).width > maxWidth && current) {
      lines.push(current);
      current = word;
    } else {
      current = test;
    }
  }
  if (current) lines.push(current);

  let wordIdx = 0;
  lines.forEach((line, li) => {
    let cursorX = x;
    const ly = y + li * lineHeight;
    for (const w of line.split(' ')) {
      const p = stagger(localTime, startTime, 0.35, wordIdx++, 0.045);
      const k = easeOutExpo(p);
      ctx.save();
      ctx.globalAlpha = clamp(k);
      ctx.fillStyle = color;
      ctx.fillText(w, cursorX, ly + (1 - k) * 12);
      ctx.restore();
      cursorX += ctx.measureText(w + ' ').width;
    }
  });
  ctx.restore();
  return lines.length * lineHeight;
}

export function drawTabularCounter(ctx, x, y, value, suffix, label, opts = {}) {
  const { accent = false, warn = false, align = 'left' } = opts;
  ctx.save();
  ctx.textAlign = align;
  ctx.textBaseline = 'top';
  ctx.font = '700 24px "JetBrains Mono", monospace';
  ctx.fillStyle = warn ? PALETTE.amber : accent ? PALETTE.emerald : PALETTE.slate;
  ctx.fillText(`${value}${suffix}`, x, y);
  ctx.font = '500 11px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillStyle = PALETTE.slateMuted;
  ctx.fillText(label, x, y + 29);
  ctx.restore();
}
