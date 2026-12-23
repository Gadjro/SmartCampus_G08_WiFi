import { PALETTE, drawCard } from '../lib/motionPrimitives.js';
import { clamp } from '../lib/ease.js';

export function drawRoamingSplitVisualizer(ctx, w, h, t, state) {
  const { rf, config } = state;
  const pad = 20;
  const cw = w - pad * 2;
  const kvrOn = config.roamingKvr;

  // Top: Clean Live RSSI Graph
  const chartH = Math.max(125, h * 0.48);
  const chartY = 14;
  drawCard(ctx, pad, chartY, cw, chartH, { r: 16 });

  const rssiToY = (rssi) => {
    const norm = clamp((rssi - -90) / (-35 - -90));
    return chartY + chartH - 18 - norm * (chartH - 46);
  };

  // -67 dBm threshold line
  const ty = rssiToY(-67);
  ctx.save();
  ctx.setLineDash([5, 5]);
  ctx.strokeStyle = 'rgba(217, 119, 6, 0.55)';
  ctx.lineWidth = 1.5;
  ctx.beginPath();
  ctx.moveTo(pad + 14, ty);
  ctx.lineTo(pad + cw - 14, ty);
  ctx.stroke();
  ctx.setLineDash([]);
  ctx.fillStyle = PALETTE.amber;
  ctx.font = '700 11px "JetBrains Mono", monospace';
  ctx.fillText('Seuil Visio -67 dBm', pad + cw - 142, ty - 6);

  ctx.fillStyle = PALETTE.slate;
  ctx.font = '700 12px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText(`Signal Wi-Fi de Tracy (${rf.activeApId} : ${rf.activeRssi.toFixed(0)} dBm)`, pad + 16, chartY + 22);

  const series = [
    { key: 'ap1', label: 'AP-01', color: '#065F46' },
    { key: 'ap2', label: 'AP-02', color: '#10B981' },
    { key: 'ap3', label: 'AP-03', color: '#475569' },
  ];
  const hist = rf.history || [];
  if (hist.length > 2) {
    series.forEach((s) => {
      ctx.beginPath();
      ctx.lineWidth = rf.activeApId === s.label ? 3 : 1.4;
      ctx.strokeStyle = s.color;
      ctx.globalAlpha = rf.activeApId === s.label ? 1 : 0.4;
      hist.forEach((sample, idx) => {
        const sx = pad + 16 + (idx / Math.max(1, hist.length - 1)) * (cw - 32);
        const sy = rssiToY(sample[s.key]);
        if (idx === 0) ctx.moveTo(sx, sy);
        else ctx.lineTo(sx, sy);
      });
      ctx.stroke();
    });
  }
  ctx.globalAlpha = 1;
  ctx.restore();

  // Bottom: Big Crystal-Clear 21.4 ms vs 469 ms Comparison Cards
  const cardY = chartY + chartH + 14;
  const cardH = Math.max(106, h - cardY - 14);
  const halfW = (cw - 14) / 2;

  drawCard(ctx, pad, cardY, halfW, cardH, {
    r: 16,
    fill: kvrOn ? '#F0FDF9' : '#FFFFFF',
    stroke: kvrOn ? PALETTE.emerald : PALETTE.border,
    lineWidth: kvrOn ? 2 : 1,
  });
  drawCard(ctx, pad + halfW + 14, cardY, halfW, cardH, {
    r: 16,
    fill: !kvrOn ? '#FFFBEB' : '#FFFFFF',
    stroke: !kvrOn ? PALETTE.amber : PALETTE.border,
    lineWidth: !kvrOn ? 2 : 1,
  });

  ctx.save();
  ctx.fillStyle = PALETTE.emerald;
  ctx.font = '700 11px "JetBrains Mono", monospace';
  ctx.fillText('AVEC 802.11k/v/r', pad + 16, cardY + 24);
  ctx.font = '800 28px "JetBrains Mono", monospace';
  ctx.fillText('21,4 ms', pad + 16, cardY + 60);
  ctx.fillStyle = PALETTE.slateMuted;
  ctx.font = '600 11.5px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText('Appel visio 100 % fluide', pad + 16, cardY + 86);

  const rx = pad + halfW + 14;
  ctx.fillStyle = PALETTE.amber;
  ctx.font = '700 11px "JetBrains Mono", monospace';
  ctx.fillText('SANS 802.11k/v/r', rx + 16, cardY + 24);
  ctx.font = '800 28px "JetBrains Mono", monospace';
  ctx.fillText('469 ms', rx + 16, cardY + 60);
  ctx.fillStyle = PALETTE.slateMuted;
  ctx.font = '600 11.5px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText('Coupure voix & gel image', rx + 16, cardY + 86);
  ctx.restore();
}
