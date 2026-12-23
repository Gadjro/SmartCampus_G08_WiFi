import { PALETTE, drawCard, drawPill } from '../lib/motionPrimitives.js';
import { easeOutExpo, stagger } from '../lib/ease.js';

export function drawLuciHostapdDeconstructed(ctx, w, h, lt, state) {
  const { config } = state;
  const pad = 20;
  const topY = 88;
  const cw = w - pad * 2;

  // Vector Deconstructed OpenWrt 23.05.5 LuCI Window
  drawCard(ctx, pad, topY, cw, 146, { r: 14 });

  // Window chrome bar
  ctx.save();
  ctx.fillStyle = '#F1F5F4';
  ctx.beginPath();
  ctx.roundRect(pad + 1, topY + 1, cw - 2, 28, [13, 13, 0, 0]);
  ctx.fill();
  ctx.fillStyle = PALETTE.slate;
  ctx.font = '700 11px "JetBrains Mono", monospace';
  ctx.fillText('OpenWrt 23.05.5 LuCI · Network → Wireless → UPL-Campus', pad + 12, topY + 19);
  ctx.restore();

  const rows = [
    { k: 'Encryption', v: 'WPA2-EAP (802.1X) + PMF Required', ok: true },
    { k: 'RADIUS Primary / Backup', v: config.radiusPrimaryUp ? '10.10.56.41:1812  |  10.10.56.42:1812' : 'FAILOVER ACTIF → 10.10.56.42:1812', ok: true },
    { k: 'Dynamic VLAN (hostapd)', v: config.dynamicVlan ? 'dynamic_vlan=1 (VLAN 10 / 20 / 30)' : 'dynamic_vlan=0 (Non segmenté)', ok: config.dynamicVlan },
    { k: 'WLAN Roaming 802.11k/v/r', v: config.roamingKvr ? 'ieee80211r=1 · mobility_domain=a1b2' : 'Désactivé (bascule 469 ms)', ok: config.roamingKvr },
  ];

  rows.forEach((row, idx) => {
    const p = easeOutExpo(stagger(lt, 0.1, 0.35, idx, 0.08));
    const ry = topY + 42 + idx * 25;
    ctx.save();
    ctx.globalAlpha = Math.max(0.2, p);
    ctx.fillStyle = PALETTE.slateMuted;
    ctx.font = '600 10.5px "Plus Jakarta Sans", Inter, sans-serif';
    ctx.fillText(row.k, pad + 14, ry + 8);

    ctx.fillStyle = row.ok ? PALETTE.emerald : PALETTE.amber;
    ctx.font = '600 10.5px "JetBrains Mono", monospace';
    ctx.textAlign = 'right';
    ctx.fillText(row.v, pad + cw - 14, ry + 8);
    ctx.restore();
  });

  // Lower hostapd / .env security card
  const codeY = topY + 158;
  drawCard(ctx, pad, codeY, cw, 92, {
    r: 14,
    fill: '#0F172A',
    stroke: 'rgba(16, 185, 129, 0.25)',
  });
  ctx.save();
  ctx.fillStyle = '#94A3B8';
  ctx.font = '600 10px "JetBrains Mono", monospace';
  ctx.fillText('# /etc/hostapd/upl_campus.conf (secrets injectés depuis .env)', pad + 14, codeY + 20);
  ctx.fillStyle = '#ECFDF5';
  ctx.font = '500 10.5px "JetBrains Mono", monospace';
  ctx.fillText(`auth_server_addr=${config.radiusPrimaryUp ? '10.10.56.41' : '10.10.56.42'}   auth_server_shared_secret=$RADIUS_SECRET`, pad + 14, codeY + 42);
  ctx.fillText(`ieee80211w=1   ieee80211r=${config.roamingKvr ? 1 : 0}   mobility_domain=a1b2`, pad + 14, codeY + 60);
  ctx.fillText(`dynamic_vlan=${config.dynamicVlan ? 1 : 0}   ap_isolate_invites=${config.apIsolate ? 1 : 0}   # 0 secret dans Git`, pad + 14, codeY + 78);
  ctx.restore();
}

export function drawValidationChecklist(ctx, w, h, lt) {
  const pad = 20;
  const topY = 88;
  const cw = w - pad * 2;

  const tests = [
    '01. Syntaxe UCI OpenWrt', '02. Config hostapd WPA2-EAP',
    '03. PMF 802.11w actif', '04. Dynamic VLAN 10/20/30',
    '05. Isolation ap_isolate=1', '06. Firewall DROP 10.10/16',
    '07. Plan RF 1/6/11 & 36/52/100', '08. Couverture 99,91% >= -67dBm',
    '09. Roaming 802.11k/v/r (21.4ms)', '10. RADIUS-01 Access-Accept',
    '11. Failover RADIUS-02 (.42)', '12. Zéro secret dans Git',
  ];

  drawCard(ctx, pad, topY, cw, 152, { r: 14 });
  const colW = (cw - 24) / 2;
  tests.forEach((txt, i) => {
    const col = i % 2;
    const row = Math.floor(i / 2);
    const p = easeOutExpo(stagger(lt, 0.05, 0.25, i, 0.04));
    const tx = pad + 12 + col * colW;
    const ty = topY + 20 + row * 22;
    ctx.save();
    ctx.globalAlpha = Math.max(0.15, p);
    ctx.fillStyle = PALETTE.emerald;
    ctx.font = '700 10px "JetBrains Mono", monospace';
    ctx.fillText('PASS', tx, ty);
    ctx.fillStyle = PALETTE.slate;
    ctx.font = '500 10px "Plus Jakarta Sans", Inter, sans-serif';
    ctx.fillText(txt, tx + 34, ty);
    ctx.restore();
  });

  // Honesty card: Real vs Simulated
  const ry = topY + 164;
  drawCard(ctx, pad, ry, cw, 82, { r: 14, fill: '#F0FDF9', stroke: 'rgba(6,95,70,0.22)' });
  ctx.save();
  ctx.fillStyle = PALETTE.emerald;
  ctx.font = '700 11px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText('Transparence Scientifique · Réel vs Modélisé', pad + 14, ry + 22);
  ctx.fillStyle = PALETTE.slate;
  ctx.font = '500 10.5px "Plus Jakarta Sans", Inter, sans-serif';
  ctx.fillText('• Réel : VM OpenWrt 23.05.5, LuCI, hostapd, FreeRADIUS Docker, tests pytest.', pad + 14, ry + 44);
  ctx.fillText('• Simulé : Propagation RF Python 2 100 m² & temps de bascule 802.11r.', pad + 14, ry + 64);
  ctx.restore();
}
