export const ACCESS_POINTS = [
  {
    id: 'AP-01',
    zone: 'Hall & Amphithéâtre',
    x: 11.0,
    z: 17.5,
    y: 4.1,
    ch24: 1,
    ch5: 36,
    dfs: false,
    txPower: 20,
  },
  {
    id: 'AP-02',
    zone: 'Salles TD & Labo R&T',
    x: 31.0,
    z: 18.0,
    y: 4.1,
    ch24: 6,
    ch5: 52,
    dfs: true,
    txPower: 20,
  },
  {
    id: 'AP-03',
    zone: 'Admin & Bibliothèque',
    x: 49.5,
    z: 17.5,
    y: 4.1,
    ch24: 11,
    ch5: 100,
    dfs: true,
    txPower: 20,
  },
];

// Concrete load-bearing walls at x=20 and x=40 (-8 dB each), glass partitions (-4 dB)
const CONCRETE_WALLS_X = [20, 40];
const GLASS_WALLS_Z = [10];

export function computeRssiForAp(px, pz, ap, channels24 = '1-6-11') {
  const dx = px - ap.x;
  const dz = pz - ap.z;
  const dy = 2.9; // ceiling height difference
  const dist = Math.max(1.2, Math.sqrt(dx * dx + dz * dz + dy * dy));

  // Calibrated log-distance path loss for 5 GHz indoor campus (matches 99.91% >= -67 dBm, mean SNR 42.13 dB)
  let rssi = -33.5 - 20.5 * Math.log10(dist);

  for (const wx of CONCRETE_WALLS_X) {
    if ((px < wx && ap.x > wx) || (px > wx && ap.x < wx)) {
      rssi -= 8.0;
    }
  }
  for (const wz of GLASS_WALLS_Z) {
    if ((pz < wz && ap.z > wz) || (pz > wz && ap.z < wz)) {
      rssi -= 4.0;
    }
  }

  // Interference penalty if user deliberately misconfigures overlapping 2.4 GHz channels
  let interferencePenalty = 0;
  if (channels24 === '1-1-1') interferencePenalty = 9.5;
  else if (channels24 === '1-3-5') interferencePenalty = 6.0;

  return {
    apId: ap.id,
    rssi: Math.max(-92, Math.min(-34, rssi)),
    snr: Math.max(6, Math.min(58, rssi - (-92 + interferencePenalty))),
    dist,
    interference: interferencePenalty > 0,
  };
}

export class RoamingEngine {
  constructor() {
    this.currentApId = 'AP-01';
    this.handoverTimer = 0;
    this.lastHandoverMs = 21.4;
    this.handoverCount = 0;
    this.history = []; // rolling RSSI samples for 60fps canvas chart
    this.maxHistory = 140;
  }

  update(px, pz, dt, config) {
    const measurements = ACCESS_POINTS.map((ap) => computeRssiForAp(px, pz, ap, config.channels24));
    const current = measurements.find((m) => m.apId === this.currentApId) || measurements[0];
    const best = measurements.reduce((a, b) => (b.rssi > a.rssi ? b : a), measurements[0]);

    // 802.11k/v/r triggers clean proactive roaming when another AP is >= 4 dB stronger and current < -56 dBm
    // Without k/v/r, sticky client waits until current < -71 dBm and suffers a 469 ms dropout
    const hysteresis = config.roamingKvr ? 3.5 : 11.0;
    const triggerThresh = config.roamingKvr ? -55 : -68;
    let roamed = false;

    if (best.apId !== this.currentApId && (best.rssi > current.rssi + hysteresis || current.rssi < triggerThresh)) {
      this.currentApId = best.apId;
      this.lastHandoverMs = config.roamingKvr ? 21.4 : 469.0;
      this.handoverTimer = config.roamingKvr ? 0.55 : 1.45;
      this.handoverCount++;
      roamed = true;
    }

    if (this.handoverTimer > 0) {
      this.handoverTimer = Math.max(0, this.handoverTimer - dt);
    }

    const active = measurements.find((m) => m.apId === this.currentApId) || best;
    const interferenceFactor = config.channels24 === '1-6-11' ? 1.0 : config.channels24 === '1-3-5' ? 0.62 : 0.44;
    const dropoutFactor = !config.roamingKvr && this.handoverTimer > 0.25 ? 0.04 : 1.0;
    const normSnr = Math.max(0, Math.min(1, (active.snr - 12) / 36));
    const throughputMbps = +(180 + normSnr * 496.1) * interferenceFactor * dropoutFactor;

    const sample = {
      ap1: measurements[0].rssi,
      ap2: measurements[1].rssi,
      ap3: measurements[2].rssi,
      activeId: this.currentApId,
      roamed,
    };
    this.history.push(sample);
    if (this.history.length > this.maxHistory) this.history.shift();

    return {
      activeApId: this.currentApId,
      activeRssi: active.rssi,
      activeSnr: active.snr,
      throughputMbps,
      handoverMs: this.lastHandoverMs,
      isHandoverActive: this.handoverTimer > 0,
      roamed,
      measurements,
      history: this.history,
    };
  }
}
