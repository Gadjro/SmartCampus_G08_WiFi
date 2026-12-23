#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CERT_DIR="${1:-${SCRIPT_DIR}/../certs}"
mkdir -p "$CERT_DIR"

if [ ! -f "$CERT_DIR/ca.pem" ]; then
  echo "[PKI] Génération de l'Autorité de Certification (UPL-PKI-ISSUING-CA)..."
  openssl req -new -x509 -days 3650 -nodes \
    -subj "/C=CI/ST=Abidjan/O=UTT-LOKO-SmartCampus/CN=UPL-PKI-ISSUING-CA" \
    -keyout "$CERT_DIR/ca.key" -out "$CERT_DIR/ca.pem" 2>/dev/null
fi

if [ ! -f "$CERT_DIR/server.pem" ]; then
  echo "[PKI] Génération du certificat serveur RADIUS-01 (radius01.campus.test)..."
  openssl req -new -nodes \
    -subj "/C=CI/ST=Abidjan/O=UTT-LOKO-SmartCampus/CN=radius01.campus.test" \
    -keyout "$CERT_DIR/server.key" -out "$CERT_DIR/server.csr" 2>/dev/null
  openssl x509 -req -in "$CERT_DIR/server.csr" -CA "$CERT_DIR/ca.pem" -CAkey "$CERT_DIR/ca.key" \
    -CAcreateserial -out "$CERT_DIR/server.pem" -days 825 2>/dev/null
fi

# Génération des certificats pour les 3 étudiants de test
for STUDENT in "etudiant.tracy@campus.test" "etudiant.ruth@campus.test" "etudiant.koffi@campus.test"; do
  SHORT="${STUDENT%@*}"
  if [ ! -f "$CERT_DIR/${SHORT}.pem" ]; then
    echo "[PKI] Génération du certificat étudiant : $STUDENT..."
    openssl req -new -nodes \
      -subj "/C=CI/ST=Abidjan/O=UTT-LOKO-SmartCampus/CN=${STUDENT}" \
      -keyout "$CERT_DIR/${SHORT}.key" -out "$CERT_DIR/${SHORT}.csr" 2>/dev/null
    openssl x509 -req -in "$CERT_DIR/${SHORT}.csr" -CA "$CERT_DIR/ca.pem" -CAkey "$CERT_DIR/ca.key" \
      -CAcreateserial -out "$CERT_DIR/${SHORT}.pem" -days 365 2>/dev/null
  fi
done

# Compatibilité ancien nom client.pem -> lien vers etudiant.tracy
if [ ! -f "$CERT_DIR/client.pem" ]; then
  cp "$CERT_DIR/etudiant.tracy.pem" "$CERT_DIR/client.pem"
  cp "$CERT_DIR/etudiant.tracy.key" "$CERT_DIR/client.key"
fi

chmod 600 "$CERT_DIR"/*.key
echo "[PKI] Tous les certificats (CA, RADIUS, 3 étudiants) sont prêts dans $CERT_DIR"
