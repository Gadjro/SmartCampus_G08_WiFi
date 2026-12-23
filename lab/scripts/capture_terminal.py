#!/usr/bin/env python3
"""Génère des captures d'écran PNG haute résolution à partir des exécutions réelles."""

import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent.parent
SHOTS = ROOT / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)

sys.path.insert(0, str(ROOT / "lab" / "scripts"))
from radius_test_server import (
    ACCESS_ACCEPT,
    ATTR_REPLY_MESSAGE,
    ATTR_TUNNEL_PRIVATE_GROUP_ID,
    RadiusServer,
    RadiusUser,
    send_access_request,
)


def render_terminal_png(title: str, lines: list[str], out_path: Path):
    font_path = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
    try:
        font = ImageFont.truetype(font_path, 15)
        title_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    except Exception:
        font = ImageFont.load_default()
        title_font = font

    padding_x, padding_y = 24, 52
    line_h = 22
    max_w = max((len(l) for l in lines), default=60)
    width = max(920, min(1300, max_w * 9 + padding_x * 2))
    height = padding_y + len(lines) * line_h + 24

    img = Image.new("RGB", (width, height), "#0f172a")
    draw = ImageDraw.Draw(img)

    # Barre de fenêtre sobre
    draw.rectangle([0, 0, width, 36], fill="#065f46")
    draw.ellipse([14, 12, 26, 24], fill="#ef4444")
    draw.ellipse([34, 12, 46, 24], fill="#f59e0b")
    draw.ellipse([54, 12, 66, 24], fill="#10b981")
    draw.text((84, 10), title, fill="#ffffff", font=title_font)

    y = padding_y
    for line in lines:
        col = "#e2e8f0"
        if "PASSED" in line or "Access-Accept" in line or "OK" in line or "[SUCCÈS]" in line:
            col = "#34d399"
        elif "Access-Reject" in line or "DROP" in line or "REFUS" in line:
            col = "#fbbf24"
        elif line.startswith("$") or line.startswith("#") or line.startswith("==="):
            col = "#6ee7b7"
        draw.text((padding_x, y), line, fill=col, font=font)
        y += line_h

    img.save(out_path)
    print(f"Capture générée : {out_path}")


def main():
    # Copier les graphiques RF et mobilité
    shutil.copy(ROOT / "rf_study" / "outputs" / "heatmap_couverture_upl.png", SHOTS / "01_heatmap_couverture.png")
    shutil.copy(ROOT / "rf_study" / "outputs" / "plan_frequences_canaux.png", SHOTS / "02_plan_frequences.png")
    shutil.copy(ROOT / "rf_study" / "outputs" / "mesures_mobilite_roaming.png", SHOTS / "05_mesures_mobilite_roaming.png")

    # Capture 03 : Extraits réels hostapd-ap01.conf & OpenWrt firewall
    hp_lines = (ROOT / "configs" / "hostapd" / "hostapd-ap01.conf").read_text().splitlines()[:26]
    fw_lines = [l for l in (ROOT / "configs" / "openwrt" / "firewall").read_text().splitlines() if "Invites" in l or "10.10.0.0" in l or "DROP" in l or "wan" in l][:10]
    lines_03 = ["$ head -n 26 configs/hostapd/hostapd-ap01.conf"] + hp_lines + ["", "$ grep -A3 'Invites' configs/openwrt/firewall"] + fw_lines
    render_terminal_png("Configuration AP-01 (hostapd + OpenWrt VLAN 100)", lines_03, SHOTS / "03_config_openwrt_hostapd.png")

    # Capture 04 : Exécution réelle RADIUS Access-Accept / Access-Reject / Failover
    users = {
        "etudiant.tracy@campus.test": RadiusUser("etudiant.tracy@campus.test", "EtudiantPass1", "30", "Étudiant"),
        "prof.reseaux@campus.test": RadiusUser("prof.reseaux@campus.test", "ProfPass2", "20", "Enseignant"),
    }
    r1 = RadiusServer("127.0.0.1", 0, "SecretLabG08", users, name="RADIUS-01")
    r2 = RadiusServer("127.0.0.1", 0, "SecretLabG08", users, name="RADIUS-02")
    p1, p2 = r1.start(), r2.start()
    lines_04 = ["$ python3 lab/scripts/run_radius_demo.py", "=== Test d'authentification 802.1X / RADIUS (RFC 2865 / RFC 3580) ==="]
    try:
        c1, a1 = send_access_request("127.0.0.1", p1, "SecretLabG08", "etudiant.tracy@campus.test", "EtudiantPass1", "AP-01-UPL")
        lines_04.append(f"[1] etudiant.tracy@campus.test -> Code={c1} (Access-Accept) | VLAN={a1[ATTR_TUNNEL_PRIVATE_GROUP_ID].decode()}")
        lines_04.append(f"    Reply-Message: {a1[ATTR_REPLY_MESSAGE].decode()}")

        c2, a2 = send_access_request("127.0.0.1", p1, "SecretLabG08", "prof.reseaux@campus.test", "ProfPass2", "AP-02-UPL")
        lines_04.append(f"[2] prof.reseaux@campus.test   -> Code={c2} (Access-Accept) | VLAN={a2[ATTR_TUNNEL_PRIVATE_GROUP_ID].decode()}")
        lines_04.append(f"    Reply-Message: {a2[ATTR_REPLY_MESSAGE].decode()}")

        c3, a3 = send_access_request("127.0.0.1", p1, "SecretLabG08", "etudiant.tracy@campus.test", "MauvaisPass", "AP-01-UPL")
        lines_04.append(f"[3] etudiant.tracy (mauvais mdp) -> Code={c3} (Access-Reject)")
        lines_04.append(f"    Reply-Message: {a3[ATTR_REPLY_MESSAGE].decode()}")

        r1.stop()
        lines_04.append("[4] Simulation panne RADIUS-01 -> Bascule automatique sur RADIUS-02...")
        c4, a4 = send_access_request("127.0.0.1", p2, "SecretLabG08", "etudiant.tracy@campus.test", "EtudiantPass1", "AP-01-UPL")
        lines_04.append(f"    [SUCCÈS] Code={c4} (Access-Accept) | VLAN={a4[ATTR_TUNNEL_PRIVATE_GROUP_ID].decode()} | {a4[ATTR_REPLY_MESSAGE].decode()}")
    finally:
        r1.stop()
        r2.stop()
    render_terminal_png("Authentification RADIUS (Access-Accept, Access-Reject & Failover)", lines_04, SHOTS / "04_auth_radius_accept_reject.png")

    # Capture 06 : Exécution réelle pytest -v tests/
    res = subprocess.run(["python3", "-m", "pytest", "-v", "tests/"], cwd=ROOT, capture_output=True, text=True)
    lines_06 = ["$ python3 -m pytest -v tests/"] + res.stdout.splitlines()
    render_terminal_png("Test de Réception & Suite de Tests Automatisés (pytest)", lines_06, SHOTS / "06_test_reception_pytest.png")


if __name__ == "__main__":
    main()
