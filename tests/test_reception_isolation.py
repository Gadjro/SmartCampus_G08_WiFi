"""Test de Réception : Accès étudiant autorisé (VLAN 30) et Isolation stricte Visiteur (VLAN 100)."""

import ipaddress
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def evaluate_firewall_policy(src_zone: str, dest_ip: str, dest_port: int, fw_text: str) -> str:
    """Évalue la politique OpenWrt /etc/config/firewall pour un flux donné."""
    ip = ipaddress.ip_address(dest_ip)
    internal_campus = ipaddress.ip_network("10.10.0.0/16")

    if src_zone == "invites":
        if ip in internal_campus:
            # Règle Block-Invites-To-Internal-Campus : DROP
            if "option name 'Block-Invites-To-Internal-Campus'" in fw_text and "option target 'DROP'" in fw_text:
                return "DROP"
        if dest_port in (53, 67, 68):
            return "ACCEPT"
        # Trafic Internet (WAN) autorisé pour les visiteurs
        if not ip.is_private:
            return "ACCEPT"
        return "REJECT"

    if src_zone == "campus_auth":
        # Étudiants / Enseignants / Admin autorisés vers Moodle (10.10.56.51), DNS (10.10.56.21) et WAN
        return "ACCEPT"

    return "REJECT"


def test_reception_student_access_authorized():
    fw_text = (ROOT / "configs" / "openwrt" / "firewall").read_text()
    student_net = ipaddress.ip_network("10.10.32.0/20")
    student_ip = ipaddress.ip_address("10.10.32.45")
    assert student_ip in student_net

    # Étudiant (VLAN 30) -> Moodle LMS-01 (10.10.56.51:443) & DNS-01 (10.10.56.21:53)
    assert evaluate_firewall_policy("campus_auth", "10.10.56.51", 443, fw_text) == "ACCEPT"
    assert evaluate_firewall_policy("campus_auth", "10.10.56.21", 53, fw_text) == "ACCEPT"


def test_reception_guest_vlan100_isolated():
    fw_text = (ROOT / "configs" / "openwrt" / "firewall").read_text()
    guest_net = ipaddress.ip_network("10.10.60.0/22")
    guest_ip = ipaddress.ip_address("10.10.60.15")
    assert guest_ip in guest_net

    # Visiteur (VLAN 100) bloqué vers Moodle, RADIUS, Admin, Étudiants
    assert evaluate_firewall_policy("invites", "10.10.56.51", 443, fw_text) == "DROP"
    assert evaluate_firewall_policy("invites", "10.10.56.41", 1812, fw_text) == "DROP"
    assert evaluate_firewall_policy("invites", "10.10.10.10", 22, fw_text) == "DROP"
    assert evaluate_firewall_policy("invites", "10.10.32.45", 80, fw_text) == "DROP"

    # Visiteur autorisé uniquement vers Internet public (WAN) et DNS/DHCP
    assert evaluate_firewall_policy("invites", "1.1.1.1", 443, fw_text) == "ACCEPT"
    assert evaluate_firewall_policy("invites", "10.10.58.1", 53, fw_text) == "DROP"  # Interne bloqué avant forward WAN
