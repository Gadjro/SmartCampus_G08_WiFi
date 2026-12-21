#!/usr/bin/env bash
# ==============================================================================
# Lancement Complet du Projet sous Linux / macOS — Smart Campus UPL (Groupe 08)
# ==============================================================================
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

[ -f ".env" ] || cp .env.example .env

echo "=== 1/4 Génération des certificats PKI ==="
bash lab/pki/generate_pki.sh "$ROOT_DIR/lab/certs"

echo "=== 2/4 Démarrage FreeRADIUS & Moodle (Docker) ==="
docker compose -f lab/docker-compose.yml up -d --no-build radius-01 radius-02 moodle-mock || \
docker compose -f lab/docker-compose.yml up -d --build radius-01 radius-02 moodle-mock

echo "=== 3/4 Démarrage OpenWrt VM (si QEMU présent) & Interface Graphique FreeRADIUS ==="
if command -v qemu-system-x86_64 >/dev/null 2>&1 && [ -f "lab/openwrt_vm/openwrt.img" ]; then
  bash lab/scripts/start_openwrt_vm.sh || true
fi
nohup python3 lab/freeradius_gui/app.py >/tmp/freeradius_gui.log 2>&1 &

echo "=== 4/4 Exécution de la suite de tests ==="
python3 -m pytest -v tests/

echo ""
echo "[PRÊT] Interface FreeRADIUS : http://127.0.0.1:18090"
echo "[PRÊT] Interface OpenWrt LuCI (si VM lancée) : http://127.0.0.1:18088/cgi-bin/luci/"
