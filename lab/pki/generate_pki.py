#!/usr/bin/env python3
"""Génération et vérification multi-plateforme (Windows / Linux) de la PKI X.509 (EAP-TLS / PEAP)."""

from datetime import datetime, timedelta, timezone
from pathlib import Path
import sys

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding, rsa
from cryptography.x509.oid import NameOID

ROOT_DIR = Path(__file__).resolve().parent.parent.parent


def _subject(cn: str) -> x509.Name:
    return x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "CI"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Abidjan"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "UTT-LOKO-SmartCampus"),
        x509.NameAttribute(NameOID.COMMON_NAME, cn),
    ])


def _write_key_cert(key_path: Path, cert_path: Path, key, cert):
    key_path.write_bytes(
        key.private_bytes(
            serialization.Encoding.PEM,
            serialization.PrivateFormat.TraditionalOpenSSL,
            serialization.NoEncryption(),
        )
    )
    cert_path.write_bytes(cert.public_bytes(serialization.Encoding.PEM))


def generate_pki(cert_dir: Path):
    cert_dir.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc)

    ca_key_path = cert_dir / "ca.key"
    ca_pem_path = cert_dir / "ca.pem"
    if ca_key_path.exists() and ca_pem_path.exists():
        ca_key = serialization.load_pem_private_key(ca_key_path.read_bytes(), password=None)
        ca_cert = x509.load_pem_x509_certificate(ca_pem_path.read_bytes())
    else:
        ca_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        ca_name = _subject("UPL-PKI-ISSUING-CA")
        ca_cert = (
            x509.CertificateBuilder()
            .subject_name(ca_name)
            .issuer_name(ca_name)
            .public_key(ca_key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(minutes=5))
            .not_valid_after(now + timedelta(days=3650))
            .add_extension(x509.BasicConstraints(ca=True, path_length=None), critical=True)
            .sign(ca_key, hashes.SHA256())
        )
        _write_key_cert(ca_key_path, ca_pem_path, ca_key, ca_cert)

    def issue_leaf(prefix: str, cn: str, days: int):
        kp = cert_dir / f"{prefix}.key"
        cp = cert_dir / f"{prefix}.pem"
        if kp.exists() and cp.exists():
            return
        leaf_key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        leaf_cert = (
            x509.CertificateBuilder()
            .subject_name(_subject(cn))
            .issuer_name(ca_cert.subject)
            .public_key(leaf_key.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(now - timedelta(minutes=5))
            .not_valid_after(now + timedelta(days=days))
            .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
            .sign(ca_key, hashes.SHA256())
        )
        _write_key_cert(kp, cp, leaf_key, leaf_cert)

    issue_leaf("server", "radius01.campus.test", 825)
    for student in ["etudiant.tracy@campus.test", "etudiant.ruth@campus.test", "etudiant.koffi@campus.test"]:
        short = student.split("@")[0]
        issue_leaf(short, student, 365)

    if not (cert_dir / "client.pem").exists():
        (cert_dir / "client.pem").write_bytes((cert_dir / "etudiant.tracy.pem").read_bytes())
        (cert_dir / "client.key").write_bytes((cert_dir / "etudiant.tracy.key").read_bytes())


def verify_cert_signed_by_ca(ca_pem_path: Path, cert_pem_path: Path) -> bool:
    ca_cert = x509.load_pem_x509_certificate(ca_pem_path.read_bytes())
    leaf_cert = x509.load_pem_x509_certificate(cert_pem_path.read_bytes())
    ca_cert.public_key().verify(
        leaf_cert.signature,
        leaf_cert.tbs_certificate_bytes,
        padding.PKCS1v15(),
        leaf_cert.signature_hash_algorithm,
    )
    return leaf_cert.issuer == ca_cert.subject


if __name__ == "__main__":
    target = Path(sys.argv[1]) if len(sys.argv) > 1 else (ROOT_DIR / "lab" / "certs")
    generate_pki(target)
    print(f"[PKI] Certificats X.509 prêts dans : {target}")
