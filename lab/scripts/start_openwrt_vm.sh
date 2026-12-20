#!/usr/bin/env bash
# ==============================================================================
# Démarrage de la machine virtuelle OpenWrt 23.05.5 (x86_64) dans QEMU
# Stockée sur /mnt/sauvegarde (aucun espace consommé sur /)
# Accès SSH : ssh -p 2222 root@127.0.0.1
# Accès LuCI Web : http://127.0.0.1:8088
# ==============================================================================
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
VM_DIR="${ROOT_DIR}/lab/openwrt_vm"
IMG="${VM_DIR}/openwrt.img"
PID_FILE="${VM_DIR}/qemu.pid"

if [ ! -f "$IMG" ]; then
  echo "[OpenWrt] Image manquante : $IMG"
  exit 1
fi

if [ -f "$PID_FILE" ] && kill -0 "$(cat "$PID_FILE")" 2>/dev/null; then
  echo "[OpenWrt] VM déjà active (PID $(cat "$PID_FILE"))"
  exit 0
fi

echo "[OpenWrt] Démarrage de OpenWrt 23.05.5 x86_64 (QEMU)..."
qemu-system-x86_64 \
  -m 256 \
  -smp 1 \
  -drive "file=${IMG},format=raw,if=virtio" \
  -nic "user,model=virtio-net-pci,hostfwd=tcp:127.0.0.1:12222-:22,hostfwd=tcp:127.0.0.1:18088-:80" \
  -display none \
  -serial "telnet:127.0.0.1:4321,server,nowait" \
  -daemonize \
  -pidfile "$PID_FILE"

echo "[OpenWrt] VM démarrée (PID $(cat "$PID_FILE")). Attente du boot (~10s)..."
sleep 10
echo "[OpenWrt] Prêt : SSH 127.0.0.1:12222 | Web LuCI http://127.0.0.1:18088"
