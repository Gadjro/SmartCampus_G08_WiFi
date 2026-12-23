import { PALETTE, drawBezierRail, drawCard, drawNodeBox, drawPacketOnRail } from '../lib/motionPrimitives.js';
import { clamp } from '../lib/ease.js';

export function drawPacketChronogram(ctx, w, h, t, state) {
  const { config, radiusTest } = state;
  const pad = 24;
  const isFailover = !config.radiusPrimaryUp;
  const isReject = radiusTest.profile === 'reject';
  const dynOn = config.dynamicVlan;

  const yTop = h * 0.28;
  const yBot = h * 0.72;
  const x1 = pad + 56;
  const x2 = w * 0.5;
  const x3 = w - pad - 62;

  // Clean 3-column flow: [Client] -> [Borne OpenWrt + Switch] -> [FreeRADIUS .41 / .42]
  drawBezierRail(ctx, x1 + 52, yTop, x2 - 64, yTop, { active: true });
  drawBezierRail(ctx, x2 + 64, yTop, x3 - 58, yTop, { active: !isFailover, warn: isFailover, dashed: isFailover });
  drawBezierRail(ctx, x2 + 64, yTop + 12, x3 - 58, yBot - 12, { active: isFailover, dashed: !isFailover });

  // Output VLAN target below center node
  drawBezierRail(ctx, x2, yTop + 30, x2, yBot - 28, { active: !isReject && dynOn, warn: isReject || !dynOn });

  const cyc = (t % 3.2) / 3.2;
  const user =
    radiusTest.profile === 'admin'
      ? 'Admin'
      : radiusTest.profile === 'prof'
        ? 'Professeur'
        : radiusTest.profile === 'reject'
          ? 'Inconnu'
          : 'Tracy';

  if (cyc < 0.45) {
    const p = clamp(cyc / 0.45);
    drawPacketOnRail(ctx, x1 + 52, yTop, x3 - 58, isFailover ? yBot - 12 : yTop, p, '802.1X Auth');
  } else if (cyc < 0.8) {
    const p = clamp((cyc - 0.45) / 0.35);
    const lbl = isReject ? 'Access-Reject' : dynOn ? `VLAN ${radiusTest.vlan}` : 'Réseau Plat !';
    drawPacketOnRail(
      ctx,
      x3 - 58,
      isFailover ? yBot - 12 : yTop,
      x2 + 64,
      yTop,
      p,
      lbl,
      isReject || !dynOn ? 'amber' : 'emerald'
    );
  } else if (!isReject && dynOn) {
    const p = clamp((cyc - 0.8) / 0.2);
    drawPacketOnRail(ctx, x2, yTop + 30, x2, yBot - 28, p, `Tag ${radiusTest.vlan}`);
  }

  // Spacious, readable nodes
  drawNodeBox(ctx, x1, yTop, 108, 56, user, 'UPL-Campus', { active: !isReject, warn: isReject });
  drawNodeBox(ctx, x2, yTop, 128, 56, state.rf.activeApId, 'OpenWrt 802.1X', { active: true });
  drawNodeBox(ctx, x3, yTop, 118, 56, 'RADIUS-01', isFailover ? 'Hors ligne' : '10.10.56.41', {
    active: !isFailover,
    warn: isFailover,
  });
  drawNodeBox(ctx, x3, yBot, 118, 56, 'RADIUS-02', isFailover ? 'Secours ACTIF' : 'Secours (.42)', {
    active: isFailover,
  });

  // Result VLAN Card (centered bottom-left)
  const resTitle = isReject
    ? 'ACCÈS REFUSÉ'
    : !dynOn
      ? 'NON ISOLÉ (ERREUR)'
      : `VLAN ${radiusTest.vlan} ATTRIBUÉ`;
  const resSub = isReject
    ? 'Compte inconnu bloqué'
    : !dynOn
      ? 'Active dynamic_vlan=1'
      : radiusTest.vlan === 30
        ? '10.10.32.0/20 · Étudiants'
        : radiusTest.vlan === 20
          ? '10.10.20.0/22 · Enseignants'
          : '10.10.10.0/24 · Admin';

  drawNodeBox(ctx, x2, yBot, 196, 56, resTitle, resSub, {
    active: !isReject && dynOn,
    warn: isReject || !dynOn,
  });
}
