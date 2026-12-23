import { PALETTE, drawCard, drawNodeBox, drawBezierRail, drawPacketOnRail, drawPill, drawSubtleGrid, drawTransitionMask } from '../lib/motionPrimitives.js';
import { drawTabularCounter } from '../lib/kineticText.js';
import { clamp, easeOutExpo, stagger } from '../lib/ease.js';
import { drawPacketChronogram } from './packetChronogram.js';
import { drawRoamingSplitVisualizer } from './roamingSplitVisualizer.js';
import { drawShieldVlan100Visualizer } from './shieldVlan100Visualizer.js';

function drawOverview(ctx, w, h, lt) {
  const pad = 20;
  const pillars = [
    { k: '01 · COUVERTURE', t: '99,91 % ≥ -67 dBm', s: '3 bornes Wi-Fi 6 sur 2 100 m²' },
    { k: '02 · SÉCURITÉ', t: '802.1X / RADIUS', s: '1 SSID → VLAN 10 / 20 / 30' },
    { k: '03 · INVITÉS', t: 'Isolation VLAN 100', s: 'Internet OK · Campus bloqué' },
    { k: '04 · MOBILITÉ', t: 'Roaming 21,4 ms', s: '802.11k/v/r sans coupure' },
  ];
  const cw = (w - pad * 2 - 14) / 2;
  const ch = Math.max(92, (h - 46) / 2);
  pillars.forEach((p, i) => {
    const col = i % 2;
    const row = Math.floor(i / 2);
    const prog = easeOutExpo(stagger(lt, 0.05, 0.4, i, 0.08));
    const x = pad + col * (cw + 14);
    const y = 16 + row * (ch + 14) + (1 - prog) * 10;
    drawCard(ctx, x, y, cw, ch, { r: 16, alpha: Math.max(0.2, prog) });
    ctx.save();
    ctx.globalAlpha = Math.max(0.2, prog);
    ctx.fillStyle = PALETTE.emerald;
    ctx.font = '700 10.5px "JetBrains Mono", monospace';
    ctx.fillText(p.k, x + 16, y + 26);
    ctx.fillStyle = PALETTE.slate;
    ctx.font = '800 16px "Plus Jakarta Sans", Inter, sans-serif';
    ctx.fillText(p.t, x + 16, y + 52);
    ctx.fillStyle = PALETTE.slateMuted;
    ctx.font = '500 12px "Plus Jakarta Sans", Inter, sans-serif';
    ctx.fillText(p.s, x + 16, y + 76);
    ctx.restore();
  });
}

function drawCoverage(ctx, w, h, lt) {
  const pad = 20;
  const cw = w - pad * 2;
  const p = easeOutExpo(clamp(lt / 1.2));
  drawCard(ctx, pad, 16, cw, 134, { r: 16 });
  drawTabularCounter(ctx, pad + 20, 34, (99.91 * Math.max(0.45, p)).toFixed(2).replace('.', ','), ' %', 'Couverture ≥ -67 dBm', { accent: true });
  drawTabularCounter(ctx, w * 0.54, 34, (42.13 * Math.max(0.45, p)).toFixed(2).replace('.', ','), ' dB', 'SNR moyen campus');

  ctx.save();
  ctx.fillStyle = '#E2E8F0';
  ctx.beginPath();
  ctx.roundRect(pad + 20, 112, cw - 40, 14, 7);
  ctx.fill();
  ctx.fillStyle = PALETTE.emerald;
  ctx.beginPath();
  ctx.roundRect(pad + 20, 112, (cw - 40) * 0.999 * Math.max(0.4, p), 14, 7);
  ctx.fill();
  ctx.restore();

  const aps = [
    { id: 'AP-01', zone: 'Hall & Amphi', ch: 'Ch 1 / 36' },
    { id: 'AP-02', zone: 'Labo R&T', ch: 'Ch 6 / 52 DFS' },
    { id: 'AP-03', zone: 'Bibliothèque', ch: 'Ch 11 / 100 DFS' },
  ];
  const aw = (cw - 16) / 3;
  aps.forEach((a, i) => {
    const ax = pad + i * (aw + 8);
    drawCard(ctx, ax, 166, aw, Math.max(92, h - 182), { r: 14 });
    ctx.save();
    ctx.fillStyle = PALETTE.emerald;
    ctx.font = '800 14px "JetBrains Mono", monospace';
    ctx.fillText(a.id, ax + 14, 196);
    ctx.fillStyle = PALETTE.slate;
    ctx.font = '700 13px "Plus Jakarta Sans", Inter, sans-serif';
    ctx.fillText(a.zone, ax + 14, 222);
    ctx.fillStyle = PALETTE.slateMuted;
    ctx.font = '600 11px "JetBrains Mono", monospace';
    ctx.fillText(a.ch, ax + 14, 244);
    ctx.restore();
  });
}

function drawSpectrum(ctx, w, h, t, state) {
  const pad = 20;
  const cw = w - pad * 2;
  const chMode = state.config.channels24;
  const isClean = chMode === '1-6-11';
  const rowH = Math.max(115, (h - 46) / 2);

  drawCard(ctx, pad, 16, cw, rowH, {
    r: 16,
    fill: isClean ? '#FFFFFF' : '#FFFBEB',
    stroke: isClean ? PALETTE.border : PALETTE.amber,
  });
  ctx.save();
  ctx.fillStyle = isClean ? PALETTE.slate : PALETTE.amber;
  ctx.font = '700 13px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText(isClean ? '2,4 GHz : Canaux 1 / 6 / 11 (Zéro interférence)' : `2,4 GHz : COLLISION DÉTECTÉE (${chMode})`, pad + 16, 40);

  const lobes =
    chMode === '1-1-1'
      ? [{ x: 0.25, lbl: 'AP-01/02/03 (Ch 1)' }]
      : chMode === '1-3-5'
        ? [{ x: 0.24, lbl: 'Ch 1' }, { x: 0.38, lbl: 'Ch 3' }, { x: 0.52, lbl: 'Ch 5' }]
        : [{ x: 0.2, lbl: 'AP-01 · Ch 1' }, { x: 0.5, lbl: 'AP-02 · Ch 6' }, { x: 0.8, lbl: 'AP-03 · Ch 11' }];

  const baseY = 16 + rowH - 18;
  lobes.forEach((l) => {
    const cx = pad + 16 + (cw - 32) * l.x;
    ctx.beginPath();
    ctx.moveTo(cx - 56, baseY);
    ctx.quadraticCurveTo(cx, baseY - 66, cx + 56, baseY);
    ctx.fillStyle = isClean ? 'rgba(16,185,129,0.16)' : 'rgba(217,119,6,0.22)';
    ctx.fill();
    ctx.strokeStyle = isClean ? PALETTE.emerald : PALETTE.amber;
    ctx.lineWidth = 2;
    ctx.stroke();
    ctx.fillStyle = isClean ? PALETTE.emerald : PALETTE.amber;
    ctx.font = '700 11px "JetBrains Mono", monospace';
    ctx.textAlign = 'center';
    ctx.fillText(l.lbl, cx, baseY - 36);
  });
  ctx.restore();

  const y2 = 16 + rowH + 14;
  drawCard(ctx, pad, y2, cw, rowH, { r: 16 });
  ctx.save();
  ctx.fillStyle = PALETTE.slate;
  ctx.font = '700 13px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText('5 GHz (80 MHz) : 36 · 52 DFS · 100 DFS', pad + 16, y2 + 24);
  const ch5 = [
    { x: 0.2, lbl: 'Ch 36', sub: 'UNII-1' },
    { x: 0.5, lbl: 'Ch 52', sub: 'DFS Radar' },
    { x: 0.8, lbl: 'Ch 100', sub: 'DFS Radar' },
  ];
  const b5Y = y2 + rowH - 18;
  ch5.forEach((c, idx) => {
    const cx = pad + 16 + (cw - 32) * c.x;
    const pulse = idx > 0 ? 0.5 + 0.5 * Math.sin(t * 3 + idx) : 0;
    ctx.beginPath();
    ctx.roundRect(cx - 58, b5Y - 52, 116, 52, [10, 10, 0, 0]);
    ctx.fillStyle = `rgba(6, 95, 70, ${0.09 + pulse * 0.08})`;
    ctx.fill();
    ctx.strokeStyle = PALETTE.emerald;
    ctx.lineWidth = 1.6;
    ctx.stroke();
    ctx.textAlign = 'center';
    ctx.fillStyle = PALETTE.slate;
    ctx.font = '700 12px "JetBrains Mono", monospace';
    ctx.fillText(c.lbl, cx, b5Y - 30);
    ctx.fillStyle = PALETTE.emerald;
    ctx.font = '600 10.5px "JetBrains Mono", monospace';
    ctx.fillText(c.sub, cx, b5Y - 12);
  });
  ctx.restore();
}

function drawEcosystem(ctx, w, h, t) {
  const cx = w * 0.5;
  const cy = h * 0.5;
  const dx = Math.min(165, w * 0.34);
  const dy = Math.min(92, h * 0.32);
  const partners = [
    { id: 'G01', sub: 'Switch Trunk', x: cx - dx, y: cy - dy },
    { id: 'G07', sub: 'FreeRADIUS', x: cx + dx, y: cy - dy },
    { id: 'G03', sub: 'DHCP / DNS', x: cx - dx, y: cy + dy },
    { id: 'G09', sub: 'Moodle LMS', x: cx + dx, y: cy + dy },
  ];
  partners.forEach((pt, idx) => {
    drawBezierRail(ctx, cx, cy, pt.x, pt.y, { active: true });
    drawPacketOnRail(ctx, cx, cy, pt.x, pt.y, (t * 0.5 + idx * 0.25) % 1, pt.id);
    drawNodeBox(ctx, pt.x, pt.y, 118, 52, pt.id, pt.sub, { active: true });
  });
  drawNodeBox(ctx, cx, cy, 134, 60, 'GROUPE 08', 'Wi-Fi & Mobilité', { active: true });
}

function drawLuciSimple(ctx, w, h, state) {
  const { config } = state;
  const pad = 20;
  const cw = w - pad * 2;
  drawCard(ctx, pad, 16, cw, h - 32, { r: 16 });
  ctx.save();
  ctx.fillStyle = '#F1F5F4';
  ctx.beginPath();
  ctx.roundRect(pad + 1, 17, cw - 2, 34, [15, 15, 0, 0]);
  ctx.fill();
  ctx.fillStyle = PALETTE.slate;
  ctx.font = '700 12px "JetBrains Mono", monospace';
  ctx.fillText('OpenWrt 23.05.5 LuCI · Configuration active', pad + 16, 38);

  const items = [
    ['Sécurité Wi-Fi', 'WPA2-Enterprise (802.1X) + PMF 802.11w', true],
    ['Serveur RADIUS', config.radiusPrimaryUp ? '10.10.56.41 (Primaire)' : '10.10.56.42 (Secours ACTIF)', true],
    ['VLAN Dynamique', config.dynamicVlan ? 'dynamic_vlan=1 (VLAN 10 / 20 / 30)' : 'Désactivé (Erreur)', config.dynamicVlan],
    ['Itinérance Rapide', config.roamingKvr ? '802.11k/v/r · mobility_domain=a1b2' : 'Désactivé (469 ms)', config.roamingKvr],
    ['Invités VLAN 100', config.apIsolate && config.firewallRule === 'DROP' ? 'ap_isolate=1 + DROP 10.10.0.0/16' : 'Protection incomplète', config.apIsolate && config.firewallRule === 'DROP'],
  ];
  const stepY = Math.min(44, (h - 90) / items.length);
  items.forEach(([k, v, ok], i) => {
    const y = 74 + i * stepY;
    ctx.fillStyle = PALETTE.slateMuted;
    ctx.font = '600 12px "Plus Jakarta Sans", Inter, sans-serif';
    ctx.textAlign = 'left';
    ctx.fillText(k, pad + 16, y);
    ctx.fillStyle = ok ? PALETTE.emerald : PALETTE.amber;
    ctx.font = '700 11.5px "JetBrains Mono", monospace';
    ctx.textAlign = 'right';
    ctx.fillText(v, pad + cw - 16, y);
  });
  ctx.restore();
}

function drawValidationSimple(ctx, w, h) {
  const pad = 20;
  const cw = w - pad * 2;
  drawCard(ctx, pad, 16, cw, 118, { r: 16, fill: '#F0FDF9', stroke: PALETTE.emerald, lineWidth: 1.6 });
  ctx.save();
  ctx.fillStyle = PALETTE.emerald;
  ctx.font = '800 32px "JetBrains Mono", monospace';
  ctx.fillText('12 / 12 PASS', pad + 20, 66);
  ctx.fillStyle = PALETTE.slate;
  ctx.font = '600 13px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText('Suite automatisée pytest validée (UCI, hostapd, RADIUS, VLAN 100)', pad + 20, 100);

  drawCard(ctx, pad, 148, cw, Math.max(96, h - 164), { r: 16 });
  ctx.fillStyle = PALETTE.slate;
  ctx.font = '700 13px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText('Transparence d’ingénieur : Réel vs Simulé', pad + 18, 178);
  ctx.fillStyle = PALETTE.emerald;
  ctx.font = '600 12px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText('✓ Réel : VM OpenWrt 23.05.5, LuCI, hostapd, Docker FreeRADIUS', pad + 18, 206);
  ctx.fillStyle = PALETTE.slateMuted;
  ctx.fillText('✓ Simulé : Propagation RF 2 100 m² & bascule 802.11r (21,4 ms)', pad + 18, 230);
  ctx.restore();
}

function drawOutroSimple(ctx, w, h) {
  const pad = 20;
  drawCard(ctx, pad, 18, w - pad * 2, h - 36, { r: 18, fill: '#F0FDF9', stroke: PALETTE.emerald, lineWidth: 2 });
  ctx.save();
  ctx.textAlign = 'center';
  ctx.fillStyle = PALETTE.emerald;
  ctx.font = '700 11.5px "JetBrains Mono", monospace';
  ctx.fillText('UTT LOKO · LICENCE 3 RÉSEAUX & TÉLÉCOMS', w * 0.5, h * 0.28);
  ctx.fillStyle = PALETTE.slate;
  ctx.font = '800 22px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText('Smart Campus UPL — Groupe 08', w * 0.5, h * 0.46);
  ctx.fillStyle = PALETTE.emerald;
  ctx.font = '700 16px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText('BROU TRACY  &  ZAO RUTH', w * 0.5, h * 0.62);
  drawPill(ctx, w * 0.5, h * 0.78, '99,91 % Couverture · 21,4 ms · 12/12 PASS', { center: true });
  ctx.restore();
}

export class MotionExplainerStage {
  constructor(canvas) {
    this.canvas = canvas;
    this.ctx = canvas.getContext('2d');
    this.lastMode = null;
    this.transitionTimer = 0;
  }

  resize() {
    const rect = this.canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    const w = Math.max(320, Math.floor(rect.width));
    const h = Math.max(240, Math.floor(rect.height));
    if (this.canvas.width !== Math.floor(w * dpr) || this.canvas.height !== Math.floor(h * dpr)) {
      this.canvas.width = Math.floor(w * dpr);
      this.canvas.height = Math.floor(h * dpr);
    }
    this.ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    this.w = w;
    this.h = h;
  }

  render(t, dt, state) {
    this.resize();
    const { ctx, w, h } = this;
    const mode = state.explainerMode || 'overview';

    if (mode !== this.lastMode) {
      this.lastMode = mode;
      this.transitionTimer = 0.55;
    }
    if (this.transitionTimer > 0) this.transitionTimer = Math.max(0, this.transitionTimer - dt);

    ctx.fillStyle = PALETTE.bg;
    ctx.fillRect(0, 0, w, h);
    drawSubtleGrid(ctx, w, h, 28);

    const lt = state.sceneLocalTime ?? t;
    if (mode === 'overview') drawOverview(ctx, w, h, lt);
    else if (mode === 'coverage') drawCoverage(ctx, w, h, lt);
    else if (mode === 'spectrum') drawSpectrum(ctx, w, h, t, state);
    else if (mode === 'ecosystem') drawEcosystem(ctx, w, h, t);
    else if (mode === 'radius') drawPacketChronogram(ctx, w, h, t, state);
    else if (mode === 'vlan100') drawShieldVlan100Visualizer(ctx, w, h, t, state);
    else if (mode === 'roaming') drawRoamingSplitVisualizer(ctx, w, h, t, state);
    else if (mode === 'luci') drawLuciSimple(ctx, w, h, state);
    else if (mode === 'validation') drawValidationSimple(ctx, w, h);
    else if (mode === 'outro') drawOutroSimple(ctx, w, h);

    if (this.transitionTimer > 0) {
      drawTransitionMask(ctx, w, h, state.transitionType || 'wipe', 1 - this.transitionTimer / 0.55);
    }
  }
}
