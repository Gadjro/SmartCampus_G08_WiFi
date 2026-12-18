#!/usr/bin/env python3
"""
Étude de couverture radio, placement des 3 Points d'Accès et Plan de Fréquences
Smart Campus UPL — Groupe 08 (Réseau Wi-Fi et mobilité)
Modèle de propagation : Log-Distance Path Loss + Multi-Wall Attenuation (ITU-R P.1238)
"""

import json
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches

OUT_DIR = Path(__file__).resolve().parent / "outputs"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Dimensions du bâtiment campus (60m x 35m)
WIDTH, HEIGHT = 60.0, 35.0
RES = 0.25  # Résolution 25 cm

# Placement optimisé des 3 Points d'Accès Wi-Fi 6/6E
APS = [
    {"id": "AP-01", "zone": "Hall & Amphithéâtre", "x": 11.0, "y": 17.5, "tx_dbm": 20.0,
     "ch_24": 1, "ch_5": 36, "ch_6": 1},
    {"id": "AP-02", "zone": "Salles TD & Labo R&T", "x": 31.0, "y": 18.0, "tx_dbm": 20.0,
     "ch_24": 6, "ch_5": 52, "ch_6": 37},
    {"id": "AP-03", "zone": "Admin & Bibliothèque", "x": 49.5, "y": 17.5, "tx_dbm": 20.0,
     "ch_24": 11, "ch_5": 100, "ch_6": 73},
]

# Murs principaux (x1, y1, x2, y2, atténuation_dB_5GHz, type)
WALLS = [
    (20.0, 0.0, 20.0, 14.0, 8.0, "Béton"),
    (20.0, 21.0, 20.0, 35.0, 8.0, "Béton"),
    (40.0, 0.0, 40.0, 14.0, 8.0, "Béton"),
    (40.0, 21.0, 40.0, 35.0, 8.0, "Béton"),
    (20.0, 14.0, 40.0, 14.0, 4.0, "Cloison"),
    (20.0, 21.0, 40.0, 21.0, 4.0, "Cloison"),
    (0.0, 14.0, 12.0, 14.0, 4.0, "Cloison"),
    (48.0, 21.0, 60.0, 21.0, 4.0, "Cloison"),
]


def segments_intersect(ax, ay, bx, by, cx, cy, dx, dy) -> bool:
    """Vérifie si le segment AB croise le segment CD."""
    def ccw(p1x, p1y, p2x, p2y, p3x, p3y):
        return (p3y - p1y) * (p2x - p1x) > (p2y - p1y) * (p3x - p1x)
    return (ccw(ax, ay, cx, cy, dx, dy) != ccw(bx, by, cx, cy, dx, dy)) and (
        ccw(ax, ay, bx, by, cx, cy) != ccw(ax, ay, bx, by, dx, dy)
    )


def compute_rssi_grid():
    xs = np.arange(0, WIDTH + RES, RES)
    ys = np.arange(0, HEIGHT + RES, RES)
    X, Y = np.meshgrid(xs, ys)

    # Paramètres 5 GHz (ITU-R P.1238 bureau/campus : L0 = 46.4 dB à 1m, n = 3.0)
    L0 = 46.4
    n = 2.9
    antenna_gain = 4.0  # dBi

    best_rssi = np.full_like(X, -120.0, dtype=float)

    for ap in APS:
        dist = np.sqrt((X - ap["x"]) ** 2 + (Y - ap["y"]) ** 2)
        dist = np.maximum(dist, 1.0)
        path_loss = L0 + 10.0 * n * np.log10(dist)

        # Calcul de l'atténuation des murs traversés
        wall_loss = np.zeros_like(X, dtype=float)
        for (wx1, wy1, wx2, wy2, att, _) in WALLS:
            # Vectorisation rapide via test d'intersection
            ax, ay = ap["x"], ap["y"]
            denom = (X - ax) * (wy2 - wy1) - (Y - ay) * (wx2 - wx1)
            valid = np.abs(denom) > 1e-9
            t = np.zeros_like(X)
            u = np.zeros_like(X)
            t[valid] = ((wx1 - ax) * (wy2 - wy1) - (wy1 - ay) * (wx2 - wx1)) / denom[valid]
            u[valid] = ((wx1 - ax) * (Y[valid] - ay) - (wy1 - ay) * (X[valid] - ax)) / denom[valid]
            hit = valid & (t >= 0.0) & (t <= 1.0) & (u >= 0.0) & (u <= 1.0)
            wall_loss[hit] += att

        rssi = ap["tx_dbm"] + antenna_gain - path_loss - wall_loss
        best_rssi = np.maximum(best_rssi, rssi)

    noise_floor = -95.0  # dBm
    snr = best_rssi - noise_floor
    return xs, ys, best_rssi, snr


def plot_heatmap(xs, ys, rssi, snr):
    fig, ax = plt.subplots(figsize=(11, 6.2), dpi=180)
    im = ax.imshow(
        rssi,
        extent=[0, WIDTH, 0, HEIGHT],
        origin="lower",
        cmap="RdYlGn",
        vmin=-85,
        vmax=-35,
        aspect="auto",
    )

    # Murs
    for (x1, y1, x2, y2, att, wtype) in WALLS:
        lw = 3.2 if wtype == "Béton" else 1.8
        ax.plot([x1, x2], [y1, y2], color="#111827", linewidth=lw)

    # Contour seuil -67 dBm (voix/vidéo)
    ax.contour(xs, ys, rssi, levels=[-67.0], colors=["#065f46"], linewidths=1.5, linestyles="--")

    # Placement des 3 AP
    for ap in APS:
        ax.scatter(ap["x"], ap["y"], s=180, c="#065f46", edgecolors="#ffffff", linewidths=2.2, zorder=5)
        ax.text(
            ap["x"], ap["y"] + 1.8,
            f"{ap['id']}\n({ap['zone']})\n2.4G:ch{ap['ch_24']} | 5G:ch{ap['ch_5']}",
            ha="center", va="bottom", fontsize=8, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.3", facecolor="#ffffff", edgecolor="#065f46", alpha=0.92),
            zorder=6,
        )

    # Annotations des zones
    ax.text(10, 4, "Amphithéâtre\n(Zone dense)", ha="center", fontsize=8.5, color="#1f2937", fontweight="bold")
    ax.text(10, 30, "Hall Accueil\n(UPL-Invites)", ha="center", fontsize=8.5, color="#1f2937", fontweight="bold")
    ax.text(30, 5, "Laboratoire R&T", ha="center", fontsize=8.5, color="#1f2937", fontweight="bold")
    ax.text(30, 29, "Salles de TD", ha="center", fontsize=8.5, color="#1f2937", fontweight="bold")
    ax.text(50, 5, "Administration", ha="center", fontsize=8.5, color="#1f2937", fontweight="bold")
    ax.text(50, 29, "Bibliothèque", ha="center", fontsize=8.5, color="#1f2937", fontweight="bold")

    cbar = fig.colorbar(im, ax=ax, pad=0.02)
    cbar.set_label("RSSI estimé à 5 GHz (dBm)", fontsize=9.5, fontweight="bold")

    cov_67 = float(np.mean(rssi >= -67.0) * 100.0)
    cov_70 = float(np.mean(rssi >= -70.0) * 100.0)
    mean_snr = float(np.mean(snr))

    ax.set_title(
        f"Étude de Couverture Radio Wi-Fi 6 (5 GHz) — Smart Campus UPL (3 Points d'Accès)\n"
        f"Couverture ≥ -67 dBm : {cov_67:.1f}%  |  ≥ -70 dBm : {cov_70:.1f}%  |  SNR moyen : {mean_snr:.1f} dB",
        fontsize=11, fontweight="bold", color="#065f46", pad=10,
    )
    ax.set_xlabel("Longueur du bâtiment (mètres)", fontsize=9.5)
    ax.set_ylabel("Largeur du bâtiment (mètres)", fontsize=9.5)
    ax.grid(True, linestyle=":", alpha=0.35, color="#374151")

    plt.tight_layout()
    out_path = OUT_DIR / "heatmap_couverture_upl.png"
    plt.savefig(out_path, dpi=180)
    plt.close(fig)
    return cov_67, cov_70, mean_snr, out_path


def plot_frequency_plan():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.4), dpi=180)

    # 2.4 GHz (Canaux 1, 6, 11 - 20 MHz)
    ax1 = axes[0]
    ch_24 = [(1, "AP-01 (ch 1)\n2412 MHz", "#065f46"),
             (6, "AP-02 (ch 6)\n2437 MHz", "#047857"),
             (11, "AP-03 (ch 11)\n2462 MHz", "#10b981")]
    for ch, label, col in ch_24:
        x = np.linspace(ch - 2.2, ch + 2.2, 100)
        y = np.maximum(0, 1 - ((x - ch) / 2.2) ** 2)
        ax1.fill_between(x, 0, y, color=col, alpha=0.28)
        ax1.plot(x, y, color=col, linewidth=2)
        ax1.text(ch, 1.05, label, ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#065f46")
    ax1.set_xlim(-1.5, 13.5)
    ax1.set_ylim(0, 1.32)
    ax1.set_xticks(range(1, 12))
    ax1.set_yticks([])
    ax1.set_title("Bande 2,4 GHz — Canaux non-chevauchants (20 MHz)", fontsize=10, fontweight="bold", color="#065f46")
    ax1.set_xlabel("Numéro de canal IEEE 802.11b/g/n/ax")
    ax1.grid(axis="x", linestyle=":", alpha=0.4)

    # 5 GHz (Canaux 36, 52, 100 - 40/80 MHz sans chevauchement)
    ax2 = axes[1]
    ch_5 = [(1, "AP-01 (ch 36)\n5180 MHz", "#065f46"),
            (2.5, "AP-02 (ch 52 DFS)\n5260 MHz", "#047857"),
            (4, "AP-03 (ch 100 DFS)\n5500 MHz", "#10b981")]
    for pos, label, col in ch_5:
        rect = patches.FancyBboxPatch((pos - 0.55, 0.05), 1.1, 0.9, boxstyle="round,pad=0.04",
                                      facecolor=col, alpha=0.25, edgecolor=col, linewidth=2)
        ax2.add_patch(rect)
        ax2.text(pos, 0.5, label, ha="center", va="center", fontsize=8.5, fontweight="bold", color="#065f46")
    ax2.set_xlim(0, 5)
    ax2.set_ylim(0, 1.2)
    ax2.set_xticks([1, 2.5, 4])
    ax2.set_xticklabels(["UNII-1 (ch 36)", "UNII-2A (ch 52)", "UNII-2C (ch 100)"])
    ax2.set_yticks([])
    ax2.set_title("Bande 5 GHz — Canaux isolés (40/80 MHz, zéro interférence)", fontsize=10, fontweight="bold", color="#065f46")
    ax2.set_xlabel("Sous-bandes 5 GHz (Wi-Fi 6)")
    ax2.grid(axis="x", linestyle=":", alpha=0.4)

    plt.tight_layout()
    out_path = OUT_DIR / "plan_frequences_canaux.png"
    plt.savefig(out_path, dpi=180)
    plt.close(fig)
    return out_path


if __name__ == "__main__":
    xs, ys, rssi, snr = compute_rssi_grid()
    cov_67, cov_70, mean_snr, hm_path = plot_heatmap(xs, ys, rssi, snr)
    fp_path = plot_frequency_plan()
    summary = {
        "building_m": [WIDTH, HEIGHT],
        "aps": APS,
        "coverage_ge_minus_67dbm_pct": round(cov_67, 2),
        "coverage_ge_minus_70dbm_pct": round(cov_70, 2),
        "mean_snr_db": round(mean_snr, 2),
        "min_rssi_dbm": round(float(np.min(rssi)), 2),
        "max_rssi_dbm": round(float(np.max(rssi)), 2),
    }
    (OUT_DIR / "rf_summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False))
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    print(f"Heatmap : {hm_path}")
    print(f"Plan fréquences : {fp_path}")
