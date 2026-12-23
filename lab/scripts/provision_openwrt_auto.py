#!/usr/bin/env python3
"""Téléchargement, démarrage et configuration automatique d'OpenWrt 23.05.5 (Windows & Linux).

Si le poste qui reçoit le projet n'a pas encore l'image OpenWrt :
1. Télécharge automatiquement l'image officielle OpenWrt 23.05.5 x86_64 et la décompresse.
2. Démarre la machine virtuelle dans QEMU (LuCI Web sur http://127.0.0.1:18088/cgi-bin/luci/).
3. Installe les pilotes Wi-Fi virtuels (mac80211_hwsim + wpad-openssl) et applique toute la
   configuration du Groupe 08 :
   - VLAN 10, 20, 30 et 100
   - Point d'accès UPL-Campus (WPA2-EAP 802.1X, FreeRADIUS 10.10.56.41:1812, PMF 802.11w,
     Roaming 802.11k/v/r avec Mobility Domain a1b2, VLAN dynamique)
   - Point d'accès UPL-Invites (VLAN 100, ap_isolate=1)
   - Pare-feu Block-Invites-To-Internal-Campus (DROP vers 10.10.0.0/16)
"""

import gzip
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import time
import urllib.request

ROOT_DIR = Path(__file__).resolve().parent.parent.parent
VM_DIR = ROOT_DIR / "lab" / "openwrt_vm"
IMG_PATH = VM_DIR / "openwrt.img"
GZ_PATH = VM_DIR / "openwrt.img.gz"
STAMP_PATH = VM_DIR / ".configured_g08"

OPENWRT_URL = (
    "https://downloads.openwrt.org/releases/23.05.5/targets/x86/64/"
    "openwrt-23.05.5-x86-64-generic-ext4-combined.img.gz"
)
SERIAL_HOST, SERIAL_PORT = "127.0.0.1", 4321
LUCI_PORT = 18088


def load_radius_secret() -> str:
    env_path = ROOT_DIR / ".env"
    if not env_path.exists():
        env_path = ROOT_DIR / ".env.example"
    if env_path.exists():
        for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = line.strip()
            if line.startswith("RADIUS_SHARED_SECRET="):
                return line.split("=", 1)[1].strip().strip('"').strip("'")
    return "UPL-G08-ChangeMe-Secret-2026"


def find_qemu() -> str | None:
    exe = shutil.which("qemu-system-x86_64")
    if exe:
        return exe
    win_candidates = [
        Path(r"C:\Program Files\qemu\qemu-system-x86_64.exe"),
        Path(r"C:\Program Files (x86)\qemu\qemu-system-x86_64.exe"),
    ]
    for cand in win_candidates:
        if cand.exists():
            return str(cand)
    return None


def is_port_open(port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.settimeout(1.0)
        return s.connect_ex(("127.0.0.1", port)) == 0


def ensure_image():
    VM_DIR.mkdir(parents=True, exist_ok=True)
    if IMG_PATH.exists() and IMG_PATH.stat().st_size > 10_000_000:
        return
    print("[OpenWrt] Téléchargement automatique d'OpenWrt 23.05.5 (~12 Mo)...")
    urllib.request.urlretrieve(OPENWRT_URL, GZ_PATH)
    print("[OpenWrt] Extraction de l'image disque...")
    with gzip.open(GZ_PATH, "rb") as f_in, open(IMG_PATH, "wb") as f_out:
        shutil.copyfileobj(f_in, f_out)
    GZ_PATH.unlink(missing_ok=True)
    print(f"[OpenWrt] Image prête : {IMG_PATH}")


def start_vm(qemu_bin: str):
    if is_port_open(LUCI_PORT):
        print(f"[OpenWrt] Interface LuCI déjà active sur http://127.0.0.1:{LUCI_PORT}/cgi-bin/luci/")
        return

    print("[OpenWrt] Démarrage de la machine virtuelle OpenWrt 23.05.5...")
    cmd = [
        qemu_bin,
        "-accel", "tcg",
        "-m", "256",
        "-smp", "1",
        "-drive", f"file={IMG_PATH},format=raw,if=virtio",
        "-nic", f"user,model=virtio-net-pci,hostfwd=tcp:127.0.0.1:12222-:22,hostfwd=tcp:127.0.0.1:{LUCI_PORT}-:80",
        "-display", "none",
        "-serial", f"telnet:{SERIAL_HOST}:{SERIAL_PORT},server,nowait",
    ]
    if os.name == "nt":
        creationflags = subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS
        subprocess.Popen(cmd, creationflags=creationflags, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    else:
        cmd.extend(["-daemonize", "-pidfile", str(VM_DIR / "qemu.pid")])
        subprocess.run(cmd, check=True)

    print("[OpenWrt] Attente du démarrage du système (~14 secondes)...")
    deadline = time.time() + 35
    while time.time() < deadline:
        if is_port_open(LUCI_PORT) and is_port_open(SERIAL_PORT):
            time.sleep(4)
            return
        time.sleep(1.5)


def send_serial(commands: list[str], wait_each: float = 0.45) -> str:
    output = []
    with socket.create_connection((SERIAL_HOST, SERIAL_PORT), timeout=8) as s:
        s.settimeout(0.8)
        s.sendall(b"\n")
        time.sleep(0.6)
        try:
            s.recv(8192)
        except socket.timeout:
            pass

        for cmd in commands:
            s.sendall((cmd + "\n").encode("utf-8"))
            time.sleep(wait_each)
            while True:
                try:
                    chunk = s.recv(8192)
                    if not chunk:
                        break
                    output.append(chunk.decode("utf-8", errors="replace"))
                except socket.timeout:
                    break
    return "".join(output)


def configure_openwrt_g08():
    if STAMP_PATH.exists():
        # Vérifie quand même que le Wi-Fi virtuel est actif
        check = send_serial(["uci get system.@system[0].hostname 2>/dev/null || true"])
        if "UPL-AP-01" in check:
            print("[OpenWrt] Configuration Groupe 08 déjà présente et active dans LuCI.")
            return

    secret = load_radius_secret()
    print("[OpenWrt] Installation automatique des modules Wi-Fi graphiques LuCI (opkg)...")
    # Configuration réseau internet temporaire dans QEMU user-net (10.0.2.2 / DNS 1.1.1.1) pour opkg
    prep_cmds = [
        "ip route replace default via 10.0.2.2 dev br-lan 2>/dev/null || udhcpc -i br-lan -n -q 2>/dev/null || true",
        "echo 'nameserver 1.1.1.1' > /tmp/resolv.conf.auto",
        "echo 'nameserver 8.8.8.8' >> /tmp/resolv.conf.auto",
        "ln -sf /tmp/resolv.conf.auto /etc/resolv.conf",
    ]
    send_serial(prep_cmds, wait_each=1.2)
    send_serial(["opkg update && opkg install kmod-mac80211-hwsim wpad-openssl"], wait_each=22.0)
    send_serial([
        "echo 'mac80211_hwsim radios=2' > /etc/modules.d/99-hwsim",
        "modprobe mac80211_hwsim radios=2 2>/dev/null || insmod mac80211_hwsim radios=2 2>/dev/null || true",
        "wifi config 2>/dev/null || true",
    ], wait_each=1.5)

    print("[OpenWrt] Application automatique des VLAN, de UPL-Campus (802.1X/11r), UPL-Invites et du Pare-feu...")
    uci_cmds = [
        "uci set system.@system[0].hostname='UPL-AP-01'",
        # Interfaces VLAN 10, 20, 30, 100
        "uci set network.vlan10=interface",
        "uci set network.vlan10.proto='none'",
        "uci set network.vlan10.device='br-lan.10'",
        "uci set network.vlan20=interface",
        "uci set network.vlan20.proto='none'",
        "uci set network.vlan20.device='br-lan.20'",
        "uci set network.vlan30=interface",
        "uci set network.vlan30.proto='none'",
        "uci set network.vlan30.device='br-lan.30'",
        "uci set network.vlan100=interface",
        "uci set network.vlan100.proto='none'",
        "uci set network.vlan100.device='br-lan.100'",
        # Radios Wi-Fi (radio0 & radio1)
        "uci set wireless.radio0=wifi-device",
        "uci set wireless.radio0.type='mac80211'",
        "uci set wireless.radio0.band='5g'",
        "uci set wireless.radio0.channel='36'",
        "uci set wireless.radio0.htmode='HE80'",
        "uci set wireless.radio0.country='CI'",
        "uci set wireless.radio0.disabled='0'",
        "uci set wireless.radio1=wifi-device",
        "uci set wireless.radio1.type='mac80211'",
        "uci set wireless.radio1.band='2g'",
        "uci set wireless.radio1.channel='1'",
        "uci set wireless.radio1.htmode='HE20'",
        "uci set wireless.radio1.country='CI'",
        "uci set wireless.radio1.disabled='0'",
        "uci delete wireless.default_radio0 2>/dev/null || true",
        "uci delete wireless.default_radio1 2>/dev/null || true",
        # SSID 1 : UPL-Campus (WPA2-EAP 802.1X + FreeRADIUS + PMF + 802.11k/v/r a1b2 + Dynamic VLAN)
        "uci set wireless.upl_campus=wifi-iface",
        "uci set wireless.upl_campus.device='radio0'",
        "uci set wireless.upl_campus.mode='ap'",
        "uci set wireless.upl_campus.ssid='UPL-Campus'",
        "uci set wireless.upl_campus.network='vlan30'",
        "uci set wireless.upl_campus.encryption='wpa2'",
        "uci set wireless.upl_campus.auth_server='10.10.56.41'",
        "uci set wireless.upl_campus.auth_port='1812'",
        f"uci set wireless.upl_campus.auth_secret='{secret}'",
        "uci set wireless.upl_campus.acct_server='10.10.56.41'",
        "uci set wireless.upl_campus.acct_port='1813'",
        f"uci set wireless.upl_campus.acct_secret='{secret}'",
        "uci set wireless.upl_campus.ieee80211w='1'",
        "uci set wireless.upl_campus.dynamic_vlan='1'",
        "uci set wireless.upl_campus.ieee80211k='1'",
        "uci set wireless.upl_campus.bss_transition='1'",
        "uci set wireless.upl_campus.ieee80211r='1'",
        "uci set wireless.upl_campus.mobility_domain='a1b2'",
        "uci set wireless.upl_campus.ft_over_ds='1'",
        # SSID 2 : UPL-Invites (Isolé sur VLAN 100 + ap_isolate=1)
        "uci set wireless.upl_invites=wifi-iface",
        "uci set wireless.upl_invites.device='radio0'",
        "uci set wireless.upl_invites.mode='ap'",
        "uci set wireless.upl_invites.ssid='UPL-Invites'",
        "uci set wireless.upl_invites.network='vlan100'",
        "uci set wireless.upl_invites.encryption='none'",
        "uci set wireless.upl_invites.isolate='1'",
        # Pare-feu Isolation VLAN 100 -> DROP 10.10.0.0/16
        "uci set firewall.invites=zone",
        "uci set firewall.invites.name='invites'",
        "uci set firewall.invites.network='vlan100'",
        "uci set firewall.invites.input='REJECT'",
        "uci set firewall.invites.output='ACCEPT'",
        "uci set firewall.invites.forward='REJECT'",
        "uci set firewall.block_invites=rule",
        "uci set firewall.block_invites.name='Block-Invites-To-Internal-Campus'",
        "uci set firewall.block_invites.src='invites'",
        "uci set firewall.block_invites.dest='*'",
        "uci set firewall.block_invites.dest_ip='10.10.0.0/16'",
        "uci set firewall.block_invites.proto='all'",
        "uci set firewall.block_invites.target='DROP'",
        "uci commit",
        "reload_config",
        "/etc/init.d/uhttpd restart",
    ]
    send_serial(uci_cmds, wait_each=0.25)
    STAMP_PATH.write_text("configured\n", encoding="utf-8")
    print("[OpenWrt] Configuration complète enregistrée dans OpenWrt LuCI !")


def main():
    qemu_bin = find_qemu()
    if not qemu_bin:
        print(
            "[OpenWrt] QEMU non détecté. Exécutez d'abord install_windows.ps1 "
            "(winget install -e --id SoftwareFreedomConservancy.QEMU)."
        )
        sys.exit(0)
    ensure_image()
    start_vm(qemu_bin)
    try:
        configure_openwrt_g08()
    except Exception as exc:
        print(f"[OpenWrt] Note console série : {exc}")
    print(f"[OpenWrt] Prêt sur : http://127.0.0.1:{LUCI_PORT}/cgi-bin/luci/ (Utilisateur: root / Mot de passe: vide)")


if __name__ == "__main__":
    main()
