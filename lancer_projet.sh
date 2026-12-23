#!/usr/bin/env bash
# ==============================================================================
# Lancement Automatique du Projet — Smart Campus UPL (Groupe 08 : Wi-Fi & Mobilité)
# ==============================================================================
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

[ -f ".env" ] || cp .env.example .env

echo "=== 1/5 Génération des certificats PKI ==="
bash lab/pki/generate_pki.sh "$ROOT_DIR/lab/certs"

echo "=== 2/5 Démarrage FreeRADIUS-01, FreeRADIUS-02 & Moodle (Docker) ==="
docker compose -f lab/docker-compose.yml up -d --no-build radius-01 radius-02 moodle-mock || \
docker compose -f lab/docker-compose.yml up -d --build radius-01 radius-02 moodle-mock

echo "=== 3/5 Téléchargement & Configuration Automatique d'OpenWrt 23.05.5 (LuCI) ==="
python3 lab/scripts/provision_openwrt_auto.py || true

echo "=== 4/5 Démarrage Interface Graphique FreeRADIUS & Studio 3D Interactif ==="
nohup python3 lab/freeradius_gui/app.py >/dev/null 2>&1 &
nohup python3 studio_3d/serve_studio.py >/dev/null 2>&1 &
sleep 1
STUDIO_URL="http://127.0.0.1:18095/"
[ -f "studio_3d/.studio_url.txt" ] && STUDIO_URL="$(cat studio_3d/.studio_url.txt)"

echo "=== 5/5 Exécution des 12 tests automatisés ==="
python3 -m pytest -v tests/

echo ""
echo "[PRÊT] 1. OpenWrt 23.05.5 LuCI : http://127.0.0.1:18088/cgi-bin/luci/ (root / mot de passe vide)"
echo "[PRÊT] 2. Interface FreeRADIUS : http://127.0.0.1:18090/"
echo "[PRÊT] 3. Studio 3D Campus UPL : ${STUDIO_URL}"
