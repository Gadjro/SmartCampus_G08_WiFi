"""Tests d'intégration RADIUS (RFC 2865/3580), PKI X.509 et Failover RADIUS-01 -> RADIUS-02."""

import subprocess
import sys
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "lab" / "scripts"))

from radius_test_server import (
    ACCESS_ACCEPT,
    ACCESS_REJECT,
    ATTR_REPLY_MESSAGE,
    ATTR_TUNNEL_PRIVATE_GROUP_ID,
    RadiusServer,
    RadiusUser,
    send_access_request,
)

TEST_SECRET = "Test-Secret-UPL-G08"
USERS = {
    "etudiant.tracy@campus.test": RadiusUser("etudiant.tracy@campus.test", "EtudiantPass1", "30", "Étudiant"),
    "etudiant.ruth@campus.test": RadiusUser("etudiant.ruth@campus.test", "EtudiantPass1", "30", "Étudiant"),
    "prof.reseaux@campus.test": RadiusUser("prof.reseaux@campus.test", "ProfPass2", "20", "Enseignant"),
    "admin.upl@campus.test": RadiusUser("admin.upl@campus.test", "AdminPass3", "10", "Administration"),
}


@pytest.fixture(scope="module")
def radius_cluster():
    r1 = RadiusServer("127.0.0.1", 0, TEST_SECRET, USERS, name="RADIUS-01")
    r2 = RadiusServer("127.0.0.1", 0, TEST_SECRET, USERS, name="RADIUS-02")
    p1 = r1.start()
    p2 = r2.start()
    yield r1, p1, r2, p2
    r1.stop()
    r2.stop()


def test_pki_generation_and_verification(tmp_path):
    cert_dir = tmp_path / "certs"
    res = subprocess.run(
        ["bash", str(ROOT / "lab" / "pki" / "generate_pki.sh"), str(cert_dir)],
        capture_output=True, text=True, check=False
    )
    assert res.returncode == 0, res.stderr
    for f in ["ca.pem", "server.pem", "client.pem"]:
        assert (cert_dir / f).exists()
    ver = subprocess.run(
        ["openssl", "verify", "-CAfile", str(cert_dir / "ca.pem"), str(cert_dir / "client.pem")],
        capture_output=True, text=True, check=False
    )
    assert ver.returncode == 0
    assert "OK" in ver.stdout


def test_student_authentication_receives_vlan30(radius_cluster):
    _, p1, _, _ = radius_cluster
    for user in ["etudiant.tracy@campus.test", "etudiant.ruth@campus.test"]:
        code, attrs = send_access_request("127.0.0.1", p1, TEST_SECRET, user, "EtudiantPass1", "AP-01-UPL")
        assert code == ACCESS_ACCEPT
        assert attrs[ATTR_TUNNEL_PRIVATE_GROUP_ID].decode() == "30"
        assert "VLAN 30" in attrs[ATTR_REPLY_MESSAGE].decode()


def test_teacher_and_admin_dynamic_vlan(radius_cluster):
    _, p1, _, _ = radius_cluster
    c_prof, a_prof = send_access_request("127.0.0.1", p1, TEST_SECRET, "prof.reseaux@campus.test", "ProfPass2", "AP-02-UPL")
    assert c_prof == ACCESS_ACCEPT
    assert a_prof[ATTR_TUNNEL_PRIVATE_GROUP_ID].decode() == "20"

    c_adm, a_adm = send_access_request("127.0.0.1", p1, TEST_SECRET, "admin.upl@campus.test", "AdminPass3", "AP-03-UPL")
    assert c_adm == ACCESS_ACCEPT
    assert a_adm[ATTR_TUNNEL_PRIVATE_GROUP_ID].decode() == "10"


def test_invalid_credentials_rejected(radius_cluster):
    _, p1, _, _ = radius_cluster
    code, attrs = send_access_request("127.0.0.1", p1, TEST_SECRET, "etudiant.tracy@campus.test", "MauvaisMotDePasse")
    assert code == ACCESS_REJECT
    assert "Access-Reject" in attrs[ATTR_REPLY_MESSAGE].decode()


def test_radius_failover_to_secondary(radius_cluster):
    r1, p1, _, p2 = radius_cluster
    r1.stop()  # Simulation panne RADIUS-01
    with pytest.raises(Exception):
        send_access_request("127.0.0.1", p1, TEST_SECRET, "etudiant.ruth@campus.test", "EtudiantPass1", timeout=0.4)

    # Bascule automatique vers RADIUS-02
    code, attrs = send_access_request("127.0.0.1", p2, TEST_SECRET, "etudiant.ruth@campus.test", "EtudiantPass1")
    assert code == ACCESS_ACCEPT
    assert attrs[ATTR_TUNNEL_PRIVATE_GROUP_ID].decode() == "30"
    assert "RADIUS-02" in attrs[ATTR_REPLY_MESSAGE].decode()
