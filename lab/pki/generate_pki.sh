#!/usr/bin/env bash
set -euo pipefail

CERT_DIR="${1:-/mnt/sauvegarde/SmartCampus_G08_WiFi/lab/certs}"
mkdir -p "$CERT_DIR"

if [ -f "$CERT_DIR/ca.pem" ] && [ -f "$CERT_DIR/server.pem" ]; then
  echo "[PKI] Certificats déjà présents dans $CERT_DIR"
  exit 0
fi

echo "[PKI] Génération de l'Autorité de Certification (UPL-PKI-ISSUING-CA)..."
openssl req -new -x509 -days 3650 -nodes \
  -subj "/C=CI/ST=Abidjan/O=UTT-LOKO-SmartCampus/CN=UPL-PKI-ISSUING-CA" \
  -keyout "$CERT_DIR/ca.key" -out "$CERT_DIR/ca.pem" 2>/dev/null

echo "[PKI] Génération du certificat serveur RADIUS-01 (radius01.campus.test)..."
openssl req -new -nodes \
  -subj "/C=CI/ST=Abidjan/O=UTT-LOKO-SmartCampus/CN=radius01.campus.test" \
  -keyout "$CERT_DIR/server.key" -out "$CERT_DIR/server.csr" 2>/dev/null
openssl x509 -req -in "$CERT_DIR/server.csr" -CA "$CERT_DIR/ca.pem" -CAkey "$CERT_DIR/ca.key" \
  -CAcreateserial -out "$CERT_DIR/server.pem" -days 825 2>/dev/null

echo "[PKI] Génération du certificat client étudiant (etudiant1@campus.test)..."
openssl req -new -nodes \
  -subj "/C=CI/ST=Abidjan/O=UTT-LOKO-SmartCampus/CN=etudiant1@campus.test" \
  -keyout "$CERT_DIR/client.key" -out "$CERT_DIR/client.csr" 2>/dev/null
openssl x509 -req -in "$CERT_DIR/client.csr" -CA "$CERT_DIR/ca.pem" -CAkey "$CERT_DIR/ca.key" \
  -CAcreateserial -out "$CERT_DIR/client.pem" -days 365 2>/dev/null

chmod 600 "$CERT_DIR"/*.key
echo "[PKI] Certificats générés avec succès dans $CERT_DIR"
