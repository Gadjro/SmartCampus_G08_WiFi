import { clamp, easeOutExpo, lerp } from './ease.js';

export const PALETTE = {
  bg: '#F7F9F8',
  surface: '#FFFFFF',
  border: 'rgba(6, 95, 70, 0.14)',
  slate: '#0F172A',
  slateMuted: '#475569',
  emerald: '#065F46',
  sage: '#10B981',
  emeraldSoft: '#ECFDF5',
  amber: '#D97706',
  amberSoft: '#FEF3C7',
};

export function drawCard(ctx, x, y, w, h, opts = {}) {
  const {
    r = 16,
    fill = PALETTE.surface,
    stroke = PALETTE.border,
    shadow = true,
    alpha = 1,
    lineWidth = 1,
  } = opts;
  ctx.save();
  ctx.globalAlpha *= alpha;
  if (shadow) {
    ctx.shadowColor = 'rgba(15, 23, 42, 0.06)';
    ctx.shadowBlur = 22;
    ctx.shadowOffsetY = 8;
  }
  ctx.beginPath();
  ctx.roundRect(x, y, w, h, r);
  ctx.fillStyle = fill;
  ctx.fill();
  ctx.shadowColor = 'transparent';
  if (stroke) {
    ctx.lineWidth = lineWidth;
    ctx.strokeStyle = stroke;
    ctx.stroke();
  }
  ctx.restore();
}

export function drawPill(ctx, x, y, text, opts = {}) {
  const {
    bg = PALETTE.emeraldSoft,
    fg = PALETTE.emerald,
    border = 'rgba(6, 95, 70, 0.22)',
    font = '600 11px "JetBrains Mono", monospace',
    px = 10,
    py = 5,
    center = false,
  } = opts;
  ctx.save();
  ctx.font = font;
  const tw = ctx.measureText(text).width;
  const w = tw + px * 2;
  const h = 22;
  const rx = center ? x - w / 2 : x;
  const ry = center ? y - h / 2 : y;
  ctx.beginPath();
  ctx.roundRect(rx, ry, w, h, 999);
  ctx.fillStyle = bg;
  ctx.fill();
  if (border) {
    ctx.lineWidth = 1;
    ctx.strokeStyle = border;
    ctx.stroke();
  }
  ctx.fillStyle = fg;
  ctx.textBaseline = 'middle';
  ctx.textAlign = 'left';
  ctx.fillText(text, rx + px, ry + h / 2 + 0.5);
  ctx.restore();
  return { w, h };
}

export function drawPacketOnRail(ctx, x0, y0, x1, y1, progress, label, variant = 'emerald') {
  const p = clamp(progress);
  if (p <= 0 || p >= 1) return;
  const cx = (x0 + x1) * 0.5;
  const cy = Math.min(y0, y1) - 24;
  const inv = 1 - p;
  const px = inv * inv * x0 + 2 * inv * p * cx + p * p * x1;
  const py = inv * inv * y0 + 2 * inv * p * cy + p * p * y1;

  const isWarn = variant === 'amber';
  const bg = isWarn ? PALETTE.amberSoft : PALETTE.emeraldSoft;
  const fg = isWarn ? PALETTE.amber : PALETTE.emerald;
  const border = isWarn ? 'rgba(217, 119, 6, 0.45)' : 'rgba(6, 95, 70, 0.35)';

  ctx.save();
  // Subtle motion trail
  for (let i = 1; i <= 3; i++) {
    const tp = clamp(p - i * 0.035);
    const ti = 1 - tp;
    const tx = ti * ti * x0 + 2 * ti * tp * cx + tp * tp * x1;
    const ty = ti * ti * y0 + 2 * ti * tp * cy + tp * tp * y1;
    ctx.beginPath();
    ctx.arc(tx, ty, 4 - i * 0.8, 0, Math.PI * 2);
    ctx.fillStyle = isWarn ? `rgba(217,119,6,${0.25 - i * 0.06})` : `rgba(16,185,129,${0.28 - i * 0.07})`;
    ctx.fill();
  }
  drawPill(ctx, px, py, label, { bg, fg, border, center: true });
  ctx.restore();
}

export function drawBezierRail(ctx, x0, y0, x1, y1, opts = {}) {
  const { active = false, warn = false, dashed = false } = opts;
  const cx = (x0 + x1) * 0.5;
  const cy = Math.min(y0, y1) - 24;
  ctx.save();
  ctx.beginPath();
  ctx.moveTo(x0, y0);
  ctx.quadraticCurveTo(cx, cy, x1, y1);
  if (dashed) ctx.setLineDash([5, 5]);
  ctx.lineWidth = active ? 2.2 : 1.4;
  ctx.strokeStyle = warn
    ? 'rgba(217, 119, 6, 0.55)'
    : active
      ? 'rgba(6, 95, 70, 0.65)'
      : 'rgba(15, 23, 42, 0.14)';
  ctx.stroke();
  ctx.restore();
}

export function drawNodeBox(ctx, cx, cy, w, h, title, sub, opts = {}) {
  const { active = false, warn = false, badge = null } = opts;
  const x = cx - w / 2;
  const y = cy - h / 2;
  drawCard(ctx, x, y, w, h, {
    r: 12,
    fill: warn ? '#FFFBEB' : active ? '#F0FDF9' : '#FFFFFF',
    stroke: warn ? 'rgba(217,119,6,0.5)' : active ? PALETTE.emerald : PALETTE.border,
    lineWidth: active || warn ? 1.8 : 1,
    shadow: true,
  });
  ctx.save();
  ctx.fillStyle = PALETTE.slate;
  ctx.font = '700 12px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText(title, cx, cy - (sub ? 7 : 0));
  if (sub) {
    ctx.fillStyle = warn ? PALETTE.amber : active ? PALETTE.emerald : PALETTE.slateMuted;
    ctx.font = '500 10px "JetBrains Mono", monospace';
    ctx.fillText(sub, cx, cy + 9);
  }
  if (badge) {
    drawPill(ctx, cx, y - 10, badge, {
      center: true,
      bg: warn ? PALETTE.amberSoft : PALETTE.emeraldSoft,
      fg: warn ? PALETTE.amber : PALETTE.emerald,
    });
  }
  ctx.restore();
}

export function drawSubtleGrid(ctx, w, h, step = 28) {
  ctx.save();
  ctx.strokeStyle = 'rgba(15, 23, 42, 0.035)';
  ctx.lineWidth = 1;
  ctx.beginPath();
  for (let x = 0; x <= w; x += step) {
    ctx.moveTo(x + 0.5, 0);
    ctx.lineTo(x + 0.5, h);
  }
  for (let y = 0; y <= h; y += step) {
    ctx.moveTo(0, y + 0.5);
    ctx.lineTo(w, y + 0.5);
  }
  ctx.stroke();
  ctx.restore();
}

export function drawTransitionMask(ctx, w, h, type, p) {
  if (p <= 0 || p >= 1) return;
  const k = easeOutExpo(p);
  ctx.save();
  ctx.strokeStyle = PALETTE.emerald;
  ctx.lineWidth = 2;
  if (type === 'iris') {
    const r = lerp(20, Math.hypot(w, h), k);
    ctx.beginPath();
    ctx.arc(w * 0.5, h * 0.5, r, 0, Math.PI * 2);
    ctx.stroke();
  } else if (type === 'wipe') {
    const x = lerp(w, 0, k);
    ctx.beginPath();
    ctx.moveTo(x + 40, 0);
    ctx.lineTo(x - 40, h);
    ctx.stroke();
  } else {
    const y = lerp(h, 0, k);
    ctx.beginPath();
    ctx.moveTo(0, y);
    ctx.lineTo(w, y);
    ctx.stroke();
  }
  ctx.restore();
}
