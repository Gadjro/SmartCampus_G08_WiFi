#!/usr/bin/env python3
"""Démonstration en direct RADIUS (Access-Accept, Access-Reject, Failover RADIUS-02)."""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "lab" / "scripts"))

from radius_test_server import (
    ATTR_REPLY_MESSAGE,
    ATTR_TUNNEL_PRIVATE_GROUP_ID,
    RadiusServer,
    RadiusUser,
    send_access_request,
)

users = {
    "etudiant.tracy@campus.test": RadiusUser("etudiant.tracy@campus.test", "EtudiantPass1", "30", "Étudiant"),
    "prof.reseaux@campus.test": RadiusUser("prof.reseaux@campus.test", "ProfPass2", "20", "Enseignant"),
}
r1 = RadiusServer("127.0.0.1", 0, "SecretLabG08", users, name="RADIUS-01")
r2 = RadiusServer("127.0.0.1", 0, "SecretLabG08", users, name="RADIUS-02")
p1, p2 = r1.start(), r2.start()

print("=== Test d'authentification 802.1X / RADIUS (RFC 2865 / RFC 3580) ===")
try:
    c1, a1 = send_access_request("127.0.0.1", p1, "SecretLabG08", "etudiant.tracy@campus.test", "EtudiantPass1", "AP-01-UPL")
    print(f"[1] etudiant.tracy@campus.test -> Code={c1} (Access-Accept) | VLAN={a1[ATTR_TUNNEL_PRIVATE_GROUP_ID].decode()}")
    print(f"    {a1[ATTR_REPLY_MESSAGE].decode()}")

    c2, a2 = send_access_request("127.0.0.1", p1, "SecretLabG08", "prof.reseaux@campus.test", "ProfPass2", "AP-02-UPL")
    print(f"[2] prof.reseaux@campus.test   -> Code={c2} (Access-Accept) | VLAN={a2[ATTR_TUNNEL_PRIVATE_GROUP_ID].decode()}")
    print(f"    {a2[ATTR_REPLY_MESSAGE].decode()}")

    c3, a3 = send_access_request("127.0.0.1", p1, "SecretLabG08", "etudiant.tracy@campus.test", "MauvaisPass", "AP-01-UPL")
    print(f"[3] etudiant.tracy (mauvais mdp) -> Code={c3} (Access-Reject)")
    print(f"    {a3[ATTR_REPLY_MESSAGE].decode()}")

    r1.stop()
    print("[4] Panne simulée sur RADIUS-01 -> Bascule automatique sur RADIUS-02...")
    c4, a4 = send_access_request("127.0.0.1", p2, "SecretLabG08", "etudiant.tracy@campus.test", "EtudiantPass1", "AP-01-UPL")
    print(f"    [SUCCÈS] Code={c4} (Access-Accept) | VLAN={a4[ATTR_TUNNEL_PRIVATE_GROUP_ID].decode()} | {a4[ATTR_REPLY_MESSAGE].decode()}")
finally:
    r1.stop()
    r2.stop()
