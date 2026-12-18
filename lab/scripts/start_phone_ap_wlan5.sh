#!/usr/bin/env bash
# ==============================================================================
# Diffusion Wi-Fi réelle sur carte USB (ex: wlan5 - Atheros AR9271)
# Permet de voir UPL-Campus (802.1X) et UPL-Invites sur votre téléphone !
# Usage : sudo bash lab/scripts/start_phone_ap_wlan5.sh [interface]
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

# Détecte automatiquement la carte USB ath9k_htc si aucun argument n'est donné
IFACE="${1:-}"
if [ -z "$IFACE" ]; then
  for dev in /sys/class/net/wlan*; do
    [ -e "$dev/device/driver" ] || continue
    drv="$(basename "$(readlink -f "$dev/device/driver")")"
    if [ "$drv" = "ath9k_htc" ]; then
      IFACE="$(basename "$dev")"
      break
    fi
  done
fi
IFACE="${IFACE:-wlan5}"

echo "[1/4] Interface cible : $IFACE (désactivation temporaire NetworkManager sur $IFACE)"
nmcli dev set "$IFACE" managed no 2>/dev/null || true
ip link set "$IFACE" down 2>/dev/null || true

echo "[2/4] Génération des certificats PKI..."
bash lab/pki/generate_pki.sh "$ROOT_DIR/lab/certs"

TMP_DIR="/tmp/upl_phone_ap"
mkdir -p "$TMP_DIR"

# Fichier utilisateurs EAP généré dynamiquement depuis .env (hors Git)
cat > "${TMP_DIR}/eap_user" <<EOF
*	PEAP,TTLS,TLS
"etudiant.tracy@campus.test"	MSCHAPV2	"${STUDENT_TEST_PASSWORD}"	[2]
"etudiant.ruth@campus.test"	MSCHAPV2	"${STUDENT_TEST_PASSWORD}"	[2]
"etudiant.koffi@campus.test"	MSCHAPV2	"${STUDENT_TEST_PASSWORD}"	[2]
"prof.reseaux@campus.test"	MSCHAPV2	"${TEACHER_TEST_PASSWORD}"	[2]
EOF

cat > "${TMP_DIR}/hostapd_phone.conf" <<EOF
interface=${IFACE}
driver=nl80211
country_code=CI
hw_mode=g
channel=6
ieee80211n=1
wmm_enabled=1

# SSID 1 : UPL-Campus (WPA2-Enterprise 802.1X PEAP/TLS)
ssid=UPL-Campus
auth_algs=1
wpa=2
wpa_key_mgmt=WPA-EAP
rsn_pairwise=CCMP
ieee8021x=1
eap_server=1
eap_user_file=${TMP_DIR}/eap_user
ca_cert=${ROOT_DIR}/lab/certs/ca.pem
server_cert=${ROOT_DIR}/lab/certs/server.pem
private_key=${ROOT_DIR}/lab/certs/server.key
eap_fast_a_id=101112131415161718191a1b1c1d1e1f

# SSID 2 : UPL-Invites (Visiteurs isolés)
bss=${IFACE}_1
ssid=UPL-Invites
auth_algs=1
wpa=0
ap_isolate=1
EOF

echo "[3/4] Attribution IP passerelle sur $IFACE..."
ip link set "$IFACE" up
ip addr flush dev "$IFACE" 2>/dev/null || true
ip addr add 10.10.32.1/24 dev "$IFACE"

echo "[4/4] Démarrage de hostapd sur $IFACE (Ctrl+C pour arrêter)..."
echo " -> SSID 1 : UPL-Campus (WPA2-Enterprise 802.1X)"
echo " -> SSID 2 : UPL-Invites (Visiteurs isolés)"
trap 'nmcli dev set "$IFACE" managed yes 2>/dev/null || true' EXIT
hostapd "${TMP_DIR}/hostapd_phone.conf"
