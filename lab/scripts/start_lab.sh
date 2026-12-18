#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$ROOT_DIR"

if [ ! -f ".env" ]; then
  echo "[INIT] Création de .env depuis .env.example..."
  cp .env.example .env
fi

bash lab/pki/generate_pki.sh "$ROOT_DIR/lab/certs"

echo "[LAB] Démarrage de la stack Docker Smart Campus UPL (Groupe 08)..."
docker compose -f lab/docker-compose.yml up -d --build
docker compose -f lab/docker-compose.yml ps
echo "[LAB] Prêt ! Pour lancer les tests : pytest -v tests/"
