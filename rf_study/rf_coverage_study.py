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
    fig, ax = plt.subplots(figsize=(10.5, 4.8), dpi=180)

    cov_67 = float(np.mean(rssi >= -67.0) * 100.0)
    cov_70 = float(np.mean(rssi >= -70.0) * 100.0)
    mean_snr = float(np.mean(snr))

    # Bâtiment en 3 zones simples et lisibles
    zones = [
        (0.0, 20.0, "Zone 1 : Hall & Amphithéâtre\n(UPL-Campus + UPL-Invites)"),
        (20.0, 20.0, "Zone 2 : Salles de TD & Labo R&T\n(UPL-Campus)"),
        (40.0, 20.0, "Zone 3 : Administration & Bibliothèque\n(UPL-Campus)"),
    ]
    for zx, zw, zlabel in zones:
        rect = patches.Rectangle((zx, 0), zw, HEIGHT, facecolor="#ecfdf5", edgecolor="#065f46", linewidth=2)
        ax.add_patch(rect)
        ax.text(zx + zw / 2.0, 4.5, zlabel, ha="center", va="center",
                fontsize=9.5, fontweight="bold", color="#065f46")

    # Cercles de couverture Wi-Fi simples autour de chaque borne
    for ap in APS:
        circle_outer = patches.Circle((ap["x"], ap["y"]), 14.5, facecolor="#10b981", alpha=0.16,
                                      edgecolor="#065f46", linestyle="--", linewidth=1.6)
        circle_inner = patches.Circle((ap["x"], ap["y"]), 7.5, facecolor="#065f46", alpha=0.14,
                                      edgecolor="none")
        ax.add_patch(circle_outer)
        ax.add_patch(circle_inner)
        ax.scatter(ap["x"], ap["y"], s=200, c="#065f46", edgecolors="#ffffff", linewidths=2.2, zorder=5)
        ax.text(
            ap["x"], ap["y"] + 3.0,
            f"{ap['id']}\n2,4G : ch {ap['ch_24']}  |  5G : ch {ap['ch_5']}",
            ha="center", va="bottom", fontsize=9, fontweight="bold", color="#065f46",
            bbox=dict(boxstyle="round,pad=0.35", facecolor="#ffffff", edgecolor="#065f46", linewidth=1.5),
            zorder=6,
        )

    ax.set_xlim(-1, WIDTH + 1)
    ax.set_ylim(-1, HEIGHT + 2)
    ax.set_xticks([0, 20, 40, 60])
    ax.set_xticklabels(["0 m", "20 m", "40 m", "60 m"])
    ax.set_yticks([0, 35])
    ax.set_yticklabels(["0 m", "35 m"])
    ax.set_title(
        f"Plan de Couverture des 3 Bornes Wi-Fi — Smart Campus UPL ({cov_67:.1f} % couvert)",
        fontsize=12, fontweight="bold", color="#065f46", pad=10,
    )
    for spine in ["top", "right"]:
        ax.spines[spine].set_visible(False)

    plt.tight_layout()
    out_path = OUT_DIR / "heatmap_couverture_upl.png"
    plt.savefig(out_path, dpi=180)
    plt.close(fig)
    return cov_67, cov_70, mean_snr, out_path


def plot_frequency_plan():
    fig, ax = plt.subplots(figsize=(10.5, 4.8), dpi=180)

    bands = [
        ("Bande 2,4 GHz\n(Portée large)", 2.2, [
            ("AP-01\nCanal 1", "#065f46"),
            ("AP-02\nCanal 6", "#047857"),
            ("AP-03\nCanal 11", "#10b981"),
        ]),
        ("Bande 5 GHz\n(Haut débit)", 1.2, [
            ("AP-01\nCanal 36", "#065f46"),
            ("AP-02\nCanal 52", "#047857"),
            ("AP-03\nCanal 100", "#10b981"),
        ]),
        ("Bande 6 GHz\n(Wi-Fi 6E / 7)", 0.2, [
            ("AP-01\nCanal 1", "#065f46"),
            ("AP-02\nCanal 37", "#047857"),
            ("AP-03\nCanal 73", "#10b981"),
        ]),
    ]

    for band_label, y_pos, aps in bands:
        ax.text(0.1, y_pos + 0.32, band_label, ha="left", va="center",
                fontsize=10, fontweight="bold", color="#065f46")
        for idx, (ap_text, col) in enumerate(aps):
            x_pos = 2.4 + idx * 2.5
            rect = patches.FancyBboxPatch(
                (x_pos, y_pos), 1.9, 0.65, boxstyle="round,pad=0.05",
                facecolor=col, alpha=0.16, edgecolor=col, linewidth=2.2
            )
            ax.add_patch(rect)
            ax.text(x_pos + 0.95, y_pos + 0.325, ap_text, ha="center", va="center",
                    fontsize=9.5, fontweight="bold", color="#065f46")

    ax.set_xlim(0, 9.8)
    ax.set_ylim(-0.05, 3.15)
    ax.axis("off")
    ax.set_title(
        "Plan de Fréquences : 1 canal séparé par borne (zéro interférence)",
        fontsize=12, fontweight="bold", color="#065f46", pad=10
    )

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
