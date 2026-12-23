export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
export const P = (t, t0, t1) => clamp((t - t0) / Math.max(1e-6, t1 - t0));
export const easeOutExpo = (x) => (x >= 1 ? 1 : x <= 0 ? 0 : 1 - Math.pow(2, -10 * x));
export const easeOutCubic = (x) => 1 - Math.pow(1 - clamp(x), 3);
export const easeInOutCubic = (x) => {
  const c = clamp(x);
  return c < 0.5 ? 4 * c * c * c : 1 - Math.pow(-2 * c + 2, 3) / 2;
};
export const easeOutBack = (x, s = 1.70158) => {
  const c = clamp(x);
  return 1 + (s + 1) * Math.pow(c - 1, 3) + s * Math.pow(c - 1, 2);
};
export const spring = (x) => {
  const c = clamp(x);
  if (c === 0 || c === 1) return c;
  return 1 - Math.exp(-6.5 * c) * Math.cos(9.5 * c);
};
export const lerp = (a, b, k) => a + (b - a) * k;
export const stagger = (t, t0, dur, i, gap = 0.09) => P(t, t0 + i * gap, t0 + i * gap + dur);
