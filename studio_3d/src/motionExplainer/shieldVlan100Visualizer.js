import { PALETTE, drawBezierRail, drawCard, drawNodeBox, drawPacketOnRail } from '../lib/motionPrimitives.js';
import { clamp } from '../lib/ease.js';

export function drawShieldVlan100Visualizer(ctx, w, h, t, state) {
  const { config } = state;
  const pad = 20;
  const cw = w - pad * 2;
  const isoOn = config.apIsolate;
  const dropOn = config.firewallRule === 'DROP';

  // Top row: 3 Clean Shield Pills
  const sw = (cw - 16) / 3;
  const shields = [
    { t: '1. ap_isolate=1', s: 'Clients isolés', ok: isoOn },
    { t: '2. VLAN 100', s: '10.10.60.0/22', ok: true },
    { t: '3. Firewall DROP', s: 'Bloque interne', ok: dropOn },
  ];
  shields.forEach((sh, i) => {
    const sx = pad + i * (sw + 8);
    drawCard(ctx, sx, 14, sw, 58, {
      r: 12,
      fill: sh.ok ? '#F0FDF9' : '#FFFBEB',
      stroke: sh.ok ? PALETTE.emerald : PALETTE.amber,
      lineWidth: 1.6,
    });
    ctx.save();
    ctx.fillStyle = sh.ok ? PALETTE.emerald : PALETTE.amber;
    ctx.font = '700 11.5px "Plus Jakarta Sans", Inter, sans-serif';
    ctx.fillText(sh.t, sx + 12, 36);
    ctx.fillStyle = PALETTE.slateMuted;
    ctx.font = '600 10.5px "JetBrains Mono", monospace';
    ctx.fillText(sh.s, sx + 12, 56);
    ctx.restore();
  });

  // Main Flow Diagram (generous space)
  const midY = h * 0.62;
  const xGuest = pad + 58;
  const xFw = w * 0.48;
  const xDest = w - pad - 66;
  const yWan = midY - 48;
  const yInt = midY + 48;

  drawBezierRail(ctx, xGuest + 50, midY, xFw - 56, midY, { active: true });
  drawBezierRail(ctx, xFw + 56, midY - 8, xDest - 58, yWan, { active: true });
  drawBezierRail(ctx, xFw + 56, midY + 8, xDest - 58, yInt, { active: !dropOn, warn: true, dashed: dropOn });

  const cyc = (t % 2.6) / 2.6;
  if (cyc < 0.45) {
    drawPacketOnRail(ctx, xGuest + 50, midY, xFw - 56, midY, clamp(cyc / 0.45), 'Web 1.1.1.1');
  } else {
    drawPacketOnRail(ctx, xFw + 56, midY - 8, xDest - 58, yWan, clamp((cyc - 0.45) / 0.55), 'OK WAN');
  }

  const cyc2 = ((t + 1.2) % 2.6) / 2.6;
  if (cyc2 < 0.45) {
    drawPacketOnRail(ctx, xGuest + 50, midY, xFw - 56, midY, clamp(cyc2 / 0.45), 'Vers Moodle', 'amber');
  } else if (dropOn) {
    const p = clamp((cyc2 - 0.45) / 0.4);
    drawPacketOnRail(ctx, xFw, midY + 10, xFw - 24, midY + 42, p, 'BLOQUÉ (DROP)', 'amber');
  } else {
    drawPacketOnRail(ctx, xFw + 56, midY + 8, xDest - 58, yInt, clamp((cyc2 - 0.45) / 0.55), 'FUITE !', 'amber');
  }

  drawNodeBox(ctx, xGuest, midY, 100, 52, 'Visiteur', 'UPL-Invites', { active: true });
  drawNodeBox(ctx, xFw, midY, 112, 56, 'Pare-feu', dropOn ? 'DROP 10.10/16' : 'OUVERT !', { active: dropOn, warn: !dropOn });
  drawNodeBox(ctx, xDest, yWan, 118, 48, 'Internet', 'Autorisé', { active: true });
  drawNodeBox(ctx, xDest, yInt, 118, 48, 'Campus Interne', dropOn ? 'Protégé' : 'EXPOSÉ !', { warn: !dropOn });
}
