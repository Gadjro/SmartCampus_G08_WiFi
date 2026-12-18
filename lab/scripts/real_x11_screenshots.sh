#!/usr/bin/env bash
set -euo pipefail

export DISPLAY=:0.0
ROOT="/mnt/sauvegarde/SmartCampus_G08_WiFi"
SHOTS="$ROOT/screenshots"
mkdir -p "$SHOTS"

capture_cmd() {
  local title="$1"
  local out_png="$2"
  local cmd="$3"

  qterminal -e bash -c "printf '\033]0;%s\007' '$title'; cd '$ROOT'; $cmd; echo ''; read -t 6 -r" &
  local pid=$!
  sleep 2.2
  local win_id
  win_id=$(xdotool search --pid "$pid" | tail -n 1 || true)
  if [ -z "$win_id" ]; then
    win_id=$(xdotool search --name "$title" | tail -n 1 || true)
  fi
  if [ -n "$win_id" ]; then
    xdotool windowsize "$win_id" 1020 640
    sleep 0.4
    /usr/bin/import -window "$win_id" "$out_png"
    echo "[OK] Capture réelle X11 enregistrée : $out_png"
  else
    echo "[WARN] Fenêtre introuvable pour $title"
  fi
  kill "$pid" 2>/dev/null || true
  wait "$pid" 2>/dev/null || true
}

capture_cmd \
  "G08 - Config OpenWrt & hostapd (UPL-Campus / UPL-Invites)" \
  "$SHOTS/03_config_openwrt_hostapd.png" \
  "echo '\$ head -n 28 configs/hostapd/hostapd-ap01.conf'; head -n 28 configs/hostapd/hostapd-ap01.conf; echo ''; echo '\$ grep -A3 Invites configs/openwrt/firewall'; grep -A3 'Invites' configs/openwrt/firewall"

capture_cmd \
  "G08 - Authentification RADIUS & Failover" \
  "$SHOTS/04_auth_radius_accept_reject.png" \
  "echo '\$ python3 lab/scripts/run_radius_demo.py'; python3 lab/scripts/run_radius_demo.py"

capture_cmd \
  "G08 - Test de Reception & Suite pytest" \
  "$SHOTS/06_test_reception_pytest.png" \
  "echo '\$ python3 -m pytest -v tests/'; python3 -m pytest -v tests/"
