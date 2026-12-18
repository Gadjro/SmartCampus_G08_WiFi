#!/usr/bin/env bash
# ==============================================================================
# Lancement des 3 Points d'Accès Wi-Fi en direct (mac80211_hwsim ou carte Wi-Fi)
# Permet de scanner et visualiser AP-01, AP-02, AP-03 (UPL-Campus + UPL-Invites)
# avec WPA2/WPA3-Enterprise 802.1X depuis votre carte Wi-Fi ou wpa_supplicant.
# Usage : sudo bash lab/scripts/start_3aps_live.sh
# ==============================================================================
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

if [ ! -f ".env" ]; then
  cp .env.example .env
fi
set -a
# shellcheck disable=SC1091
source .env
set +a

echo "[1/4] Chargement de 4 radios virtuelles mac80211_hwsim (3 AP + 1 Station client)..."
modprobe mac80211_hwsim radios=4

echo "[2/4] Génération des certificats PKI (CA + RADIUS + 3 étudiants)..."
bash lab/pki/generate_pki.sh "$ROOT_DIR/lab/certs"

echo "[3/4] Préparation des fichiers hostapd temporaires (avec secret depuis .env)..."
TMP_DIR="/tmp/upl_g08_live"
mkdir -p "$TMP_DIR"

# Remplace 10.10.56.41 par 127.0.0.1 pour test local autonome et injecte le secret
for i in 1 2 3; do
  AP="ap0${i}"
  IFACE="wlan$((i - 1))"
  sed \
    -e "s|^interface=wlan0|interface=${IFACE}|" \
    -e "s|^bss=wlan0_1|bss=${IFACE}_1|" \
    -e "s|__RADIUS_SECRET__|${RADIUS_SHARED_SECRET}|g" \
    -e "s|10.10.56.41|127.0.0.1|g" \
    -e "s|10.10.56.42|127.0.0.1|g" \
    -e "s|/etc/hostapd/hostapd.vlan|${ROOT_DIR}/configs/hostapd/hostapd.vlan|" \
    "configs/hostapd/hostapd-${AP}.conf" > "${TMP_DIR}/hostapd-${AP}.conf"
done

echo "[4/4] Démarrage du serveur RADIUS local (127.0.0.1:1812) et des 3 APs..."
python3 -c "
import time, os
from pathlib import Path
import sys
sys.path.insert(0, '${ROOT_DIR}/lab/scripts')
from radius_test_server import RadiusServer, RadiusUser
users = {
    'etudiant.tracy@campus.test': RadiusUser('etudiant.tracy@campus.test', os.environ['STUDENT_TEST_PASSWORD'], '30', 'Étudiant'),
    'etudiant.ruth@campus.test': RadiusUser('etudiant.ruth@campus.test', os.environ['STUDENT_TEST_PASSWORD'], '30', 'Étudiant'),
    'etudiant.koffi@campus.test': RadiusUser('etudiant.koffi@campus.test', os.environ['STUDENT_TEST_PASSWORD'], '30', 'Étudiant'),
    'prof.reseaux@campus.test': RadiusUser('prof.reseaux@campus.test', os.environ['TEACHER_TEST_PASSWORD'], '20', 'Enseignant'),
}
srv = RadiusServer('127.0.0.1', 1812, os.environ['RADIUS_SHARED_SECRET'], users, name='RADIUS-01')
srv.start()
print('[RADIUS] Serveur prêt sur 127.0.0.1:1812')
while True:
    time.sleep(1)
" &
RADIUS_PID=$!

trap 'kill $RADIUS_PID 2>/dev/null || true; pkill -f "hostapd.*upl_g08_live" 2>/dev/null || true' EXIT

hostapd -B "${TMP_DIR}/hostapd-ap01.conf"
hostapd -B "${TMP_DIR}/hostapd-ap02.conf"
hostapd -B "${TMP_DIR}/hostapd-ap03.conf"

echo ""
echo "=== LES 3 POINTS D'ACCÈS SONT ACTIFS ! ==="
echo "Vous pouvez maintenant scanner avec : iw dev wlan3 scan | grep -E 'SSID|signal|RSN|FT'"
echo "Appuyez sur Ctrl+C pour arrêter les 3 bornes et le serveur RADIUS."
wait $RADIUS_PID
