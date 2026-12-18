#!/usr/bin/env python3
"""
Étude des mécanismes 802.11k / 802.11v / 802.11r et Mesures de Mobilité
(RSSI, SNR, Débit, Latence et Temps de Roaming)
Smart Campus UPL — Groupe 08
"""

import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT_DIR = Path(__file__).resolve().parent / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

APS = [
    {"id": "AP-01", "x": 11.0, "y": 17.5},
    {"id": "AP-02", "x": 31.0, "y": 18.0},
    {"id": "AP-03", "x": 49.5, "y": 17.5},
]


def rssi_at(x: float, y: float, ap_x: float, ap_y: float) -> float:
    d = max(1.0, float(np.hypot(x - ap_x, y - ap_y)))
    # Modèle 5 GHz + perte murale légère le long du couloir (y=17.5)
    walls = 0
    if (ap_x < 20.0 <= x) or (x < 20.0 <= ap_x):
        walls += 1
    if (ap_x < 40.0 <= x) or (x < 40.0 <= ap_x):
        walls += 1
    return 20.0 + 4.0 - (46.4 + 29.0 * np.log10(d)) - (walls * 4.0)


def snr_to_throughput_mbps(snr: float) -> float:
    """Mapping réaliste SNR (dB) -> Débit utile TCP Wi-Fi 6 (HE80, 2x2 MIMO)."""
    if snr < 10:
        return 12.0
    if snr < 18:
        return 45.0 + (snr - 10) * 8.0
    if snr < 28:
        return 110.0 + (snr - 18) * 22.0
    if snr < 38:
        return 330.0 + (snr - 28) * 28.0
    return min(680.0, 610.0 + (snr - 38) * 7.0)


def run_simulation():
    # Trajet de l'étudiant : x = 4 m -> 56 m à 1.2 m/s (43.3 secondes)
    xs = np.linspace(4.0, 56.0, 260)
    times = (xs - 4.0) / 1.2
    y = 17.5
    noise_floor = -95.0

    rssi_ap1 = np.array([rssi_at(x, y, APS[0]["x"], APS[0]["y"]) for x in xs])
    rssi_ap2 = np.array([rssi_at(x, y, APS[1]["x"], APS[1]["y"]) for x in xs])
    rssi_ap3 = np.array([rssi_at(x, y, APS[2]["x"], APS[2]["y"]) for x in xs])

    # Avec 802.11k/v/r : l'étudiant bascule dès que le voisin dépasse de +3 dB (hystérésis)
    current_ap = 0
    active_rssi = []
    active_ap = []
    roam_events_kvr = []

    all_rssi = np.vstack([rssi_ap1, rssi_ap2, rssi_ap3])
    for i in range(len(xs)):
        best = int(np.argmax(all_rssi[:, i]))
        if best != current_ap and all_rssi[best, i] >= all_rssi[current_ap, i] + 3.0:
            roam_events_kvr.append((times[i], xs[i], APS[current_ap]["id"], APS[best]["id"]))
            current_ap = best
        active_rssi.append(all_rssi[current_ap, i])
        active_ap.append(current_ap)

    active_rssi = np.array(active_rssi)
    snr = active_rssi - noise_floor
    throughput = np.array([snr_to_throughput_mbps(s) for s in snr])

    # Latence de base ~4-9 ms, avec pics lors du roaming
    rng = np.random.default_rng(42)
    latency_kvr = 4.5 + np.maximum(0, (35.0 - snr) * 0.25) + rng.normal(0, 0.4, len(xs))
    latency_no_kvr = latency_kvr.copy()

    roam_times_kvr_ms = []
    roam_times_legacy_ms = []
    for (t_ev, _, _, _) in roam_events_kvr:
        idx = int(np.argmin(np.abs(times - t_ev)))
        roam_ms_kvr = float(rng.uniform(21.0, 29.0))
        roam_ms_leg = float(rng.uniform(460.0, 620.0))
        roam_times_kvr_ms.append(round(roam_ms_kvr, 1))
        roam_times_legacy_ms.append(round(roam_ms_leg, 1))
        latency_kvr[idx] += roam_ms_kvr
        latency_no_kvr[idx] += roam_ms_leg
        # Baisse brève du débit sans 11r
        throughput[idx] *= 0.88

    # Génération du graphique multi-panneaux
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 7.2), dpi=180)

    # 1. RSSI par AP & RSSI actif
    ax = axes[0, 0]
    ax.plot(times, rssi_ap1, "--", color="#6ee7b7", linewidth=1.4, label="AP-01 (ch 36)")
    ax.plot(times, rssi_ap2, "--", color="#34d399", linewidth=1.4, label="AP-02 (ch 52)")
    ax.plot(times, rssi_ap3, "--", color="#10b981", linewidth=1.4, label="AP-03 (ch 100)")
    ax.plot(times, active_rssi, color="#065f46", linewidth=2.4, label="RSSI Client (802.11k/v/r)")
    ax.axhline(-67, color="#dc2626", linestyle=":", linewidth=1.2, label="Seuil VoIP (-67 dBm)")
    ax.set_title("1. RSSI le long du parcours (AP-01 → AP-02 → AP-03)", fontsize=10, fontweight="bold", color="#065f46")
    ax.set_xlabel("Temps de déplacement (s)")
    ax.set_ylabel("RSSI (dBm)")
    ax.legend(fontsize=7.5, loc="lower right")
    ax.grid(True, linestyle=":", alpha=0.4)

    # 2. SNR et Débit utile Wi-Fi 6
    ax = axes[0, 1]
    ax2 = ax.twinx()
    l1 = ax.plot(times, snr, color="#047857", linewidth=2, label="SNR (dB)")
    l2 = ax2.plot(times, throughput, color="#065f46", linestyle="-.", linewidth=2, label="Débit utile (Mbps)")
    ax.set_title("2. Rapport Signal/Bruit (SNR) et Débit Wi-Fi 6", fontsize=10, fontweight="bold", color="#065f46")
    ax.set_xlabel("Temps de déplacement (s)")
    ax.set_ylabel("SNR (dB)", color="#047857")
    ax2.set_ylabel("Débit TCP (Mbps)", color="#065f46")
    lines = l1 + l2
    labels = [l.get_label() for l in lines]
    ax.legend(lines, labels, fontsize=8, loc="lower right")
    ax.grid(True, linestyle=":", alpha=0.4)

    # 3. Latence et pics d'itinérance
    ax = axes[1, 0]
    ax.plot(times, latency_no_kvr, color="#9ca3af", linewidth=1.6, label="Sans 802.11k/v/r (pic ~500 ms)")
    ax.plot(times, latency_kvr, color="#065f46", linewidth=2.2, label="Avec 802.11k/v/r (pic < 35 ms)")
    ax.set_title("3. Latence réseau et impact du Roaming", fontsize=10, fontweight="bold", color="#065f46")
    ax.set_xlabel("Temps de déplacement (s)")
    ax.set_ylabel("Latence RTT (ms)")
    ax.legend(fontsize=8, loc="upper right")
    ax.grid(True, linestyle=":", alpha=0.4)

    # 4. Comparaison temps de roaming (barres)
    ax = axes[1, 1]
    categories = ["Roaming 1\n(AP-01 → AP-02)", "Roaming 2\n(AP-02 → AP-03)"]
    x_pos = np.arange(len(categories))
    w = 0.34
    ax.bar(x_pos - w / 2, roam_times_legacy_ms[:2], width=w, color="#d1d5db", edgecolor="#4b5563", label="802.1X Classique")
    ax.bar(x_pos + w / 2, roam_times_kvr_ms[:2], width=w, color="#065f46", label="802.11k/v/r (Fast FT)")
    ax.axhline(50, color="#047857", linestyle="--", linewidth=1.2, label="Seuil temps réel (50 ms)")
    for i, (v_leg, v_kvr) in enumerate(zip(roam_times_legacy_ms[:2], roam_times_kvr_ms[:2])):
        ax.text(i - w / 2, v_leg + 12, f"{v_leg} ms", ha="center", fontsize=8.5, fontweight="bold", color="#374151")
        ax.text(i + w / 2, v_kvr + 12, f"{v_kvr} ms", ha="center", fontsize=8.5, fontweight="bold", color="#065f46")
    ax.set_xticks(x_pos)
    ax.set_xticklabels(categories)
    ax.set_ylim(0, max(roam_times_legacy_ms[:2]) * 1.2)
    ax.set_title("4. Temps de bascule (Handoff) : Gain 802.11k/v/r", fontsize=10, fontweight="bold", color="#065f46")
    ax.set_ylabel("Durée de coupure (ms)")
    ax.legend(fontsize=8, loc="upper right")
    ax.grid(axis="y", linestyle=":", alpha=0.4)

    plt.suptitle("Campagne de Mesures Radio & Mobilité 802.11k/v/r — Smart Campus UPL (Groupe 08)",
                 fontsize=12, fontweight="bold", color="#065f46", y=0.99)
    plt.tight_layout(rect=[0, 0, 1, 0.96])
    out_img = OUT_DIR / "mesures_mobilite_roaming.png"
    plt.savefig(out_img, dpi=180)
    plt.close(fig)

    summary = {
        "min_active_rssi_dbm": round(float(np.min(active_rssi)), 2),
        "mean_active_rssi_dbm": round(float(np.mean(active_rssi)), 2),
        "mean_snr_db": round(float(np.mean(snr)), 2),
        "mean_throughput_mbps": round(float(np.mean(throughput)), 1),
        "max_throughput_mbps": round(float(np.max(throughput)), 1),
        "roam_events": [
            {"time_s": round(float(t), 1), "x_m": round(float(x), 1), "from": f, "to": to}
            for (t, x, f, to) in roam_events_kvr
        ],
        "roam_time_legacy_ms": roam_times_legacy_ms,
        "roam_time_80211kvr_ms": roam_times_kvr_ms,
        "gain_pct": round((1.0 - np.mean(roam_times_kvr_ms) / np.mean(roam_times_legacy_ms)) * 100.0, 1),
    }
    (OUT_DIR / "mobility_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run_simulation()
