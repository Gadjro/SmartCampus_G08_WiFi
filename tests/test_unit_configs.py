"""Tests unitaires des configurations OpenWrt, hostapd, plan de fréquences et sécurité Git."""

import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_gitignore_protects_secrets():
    gitignore = (ROOT / ".gitignore").read_text()
    assert ".env" in gitignore
    assert "lab/certs/" in gitignore
    assert "*.key" in gitignore


def test_no_hardcoded_secrets_in_configs():
    for path in list((ROOT / "configs").rglob("*")) + list((ROOT / "lab" / "freeradius").rglob("*")):
        if path.is_file():
            content = path.read_text()
            assert "EtudiantUPL2026!" not in content, f"Secret trouvé dans {path}"
            assert "UPL-G08-ChangeMe-Secret-2026" not in content, f"Secret trouvé dans {path}"


def test_openwrt_vlans_and_guest_isolation():
    net = (ROOT / "configs" / "openwrt" / "network").read_text()
    fw = (ROOT / "configs" / "openwrt" / "firewall").read_text()

    for vlan in ["10", "20", "30", "60", "90", "100"]:
        assert f"option vlan '{vlan}'" in net

    assert "option name 'Block-Invites-To-Internal-Campus'" in fw
    assert "option dest_ip '10.10.0.0/16'" in fw
    assert "option target 'DROP'" in fw


def test_hostapd_non_overlapping_channels_and_kvr():
    channels_5g = []
    for ap in ["ap01", "ap02", "ap03"]:
        conf = (ROOT / "configs" / "hostapd" / f"hostapd-{ap}.conf").read_text()
        m = re.search(r"^channel=(\d+)", conf, re.MULTILINE)
        assert m, f"Canal manquant dans {ap}"
        channels_5g.append(int(m.group(1)))

        assert "ieee8021x=1" in conf
        assert "dynamic_vlan=1" in conf
        assert "rrm_neighbor_report=1" in conf  # 802.11k
        assert "bss_transition=1" in conf       # 802.11v
        assert "mobility_domain=a1b2" in conf   # 802.11r
        assert "ap_isolate=1" in conf           # Isolation visiteurs
        assert "bridge=br-vlan100" in conf

        # Validation syntaxique réelle par le binaire hostapd si présent
        hostapd_bin = Path("/usr/sbin/hostapd")
        if hostapd_bin.exists():
            import tempfile
            parsed = conf.replace("__RADIUS_SECRET__", "TestSecret123").replace(
                "vlan_file=/etc/hostapd/hostapd.vlan",
                f"vlan_file={ROOT / 'configs' / 'hostapd' / 'hostapd.vlan'}",
            )
            with tempfile.NamedTemporaryFile("w", suffix=".conf", delete=False) as tf:
                tf.write(parsed)
                tmp_path = tf.name
            try:
                res = subprocess.run([str(hostapd_bin), "-dd", "-t", tmp_path], capture_output=True, text=True, timeout=3)
                assert "errors found in configuration file" not in res.stdout
                assert "unknown configuration item" not in res.stdout
            finally:
                Path(tmp_path).unlink(missing_ok=True)

    assert channels_5g == [36, 52, 100], f"Canaux 5 GHz attendus [36, 52, 100], trouvés {channels_5g}"
    assert len(set(channels_5g)) == 3


def test_docker_compose_portable_syntax():
    # Vérifie que docker-compose.yml est valide (Windows/Linux)
    env_file = ROOT / ".env"
    created_temp = False
    if not env_file.exists():
        env_file.write_text((ROOT / ".env.example").read_text())
        created_temp = True
    try:
        res = subprocess.run(
            ["docker", "compose", "-f", str(ROOT / "lab" / "docker-compose.yml"), "config", "-q"],
            capture_output=True, text=True, check=False
        )
        assert res.returncode == 0, f"Erreur docker compose config: {res.stderr}"
    finally:
        if created_temp and env_file.exists():
            env_file.unlink()
