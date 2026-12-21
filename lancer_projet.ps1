# ==============================================================================
# Lancement Complet du Projet sous Windows — Smart Campus UPL (Groupe 08)
# Démarre FreeRADIUS-01/02, Moodle mock, l'interface graphique Web (18090)
# et exécute tous les tests automatisés.
# ==============================================================================
$ErrorActionPreference = "Stop"
$RootDir = $PSScriptRoot
Set-Location $RootDir

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
}

Write-Host "=== 1/4 Génération des certificats PKI (via Docker Alpine/OpenSSL) ===" -ForegroundColor Cyan
if (-not (Test-Path "lab/certs/ca.pem")) {
    New-Item -ItemType Directory -Force -Path "lab/certs" | Out-Null
    docker run --rm -v "${RootDir}/lab/certs:/certs" alpine:3.20 sh -c "apk add --no-cache openssl && openssl req -new -x509 -days 3650 -nodes -subj '/C=CI/ST=Abidjan/O=UTT-LOKO-SmartCampus/CN=UPL-PKI-ISSUING-CA' -keyout /certs/ca.key -out /certs/ca.pem && openssl req -new -nodes -subj '/C=CI/ST=Abidjan/O=UTT-LOKO-SmartCampus/CN=radius01.campus.test' -keyout /certs/server.key -out /certs/server.csr && openssl x509 -req -in /certs/server.csr -CA /certs/ca.pem -CAkey /certs/ca.key -CAcreateserial -out /certs/server.pem -days 825"
}

Write-Host "=== 2/4 Démarrage des serveurs FreeRADIUS & Moodle (Docker) ===" -ForegroundColor Cyan
docker compose -f lab/docker-compose.yml up -d --build radius-01 radius-02 moodle-mock
docker compose -f lab/docker-compose.yml ps

Write-Host "=== 3/4 Démarrage de l'interface graphique FreeRADIUS (http://127.0.0.1:18090) ===" -ForegroundColor Cyan
Start-Process python -ArgumentList "lab/freeradius_gui/app.py" -WindowStyle Hidden

Write-Host "=== 4/4 Exécution des tests unitaires et d'intégration ===" -ForegroundColor Cyan
python -m pytest -v tests/

Write-Host "`n[PRÊT POUR LA PRÉSENTATION]" -ForegroundColor Green
Write-Host " - Interface graphique FreeRADIUS : http://127.0.0.1:18090"
Write-Host " - Comptes de test : etudiant.tracy@campus.test / etudiant.ruth@campus.test / prof.reseaux@campus.test"
