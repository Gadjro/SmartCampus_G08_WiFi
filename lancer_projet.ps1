# ==============================================================================
# Lancement Complet du Projet sous Windows — Smart Campus UPL (Groupe 08)
# Démarre FreeRADIUS-01/02, OpenWrt 23.05.5 LuCI pré-configuré, l'interface Web
# FreeRADIUS, le Studio 3D Interactif et exécute les 12 tests automatisés.
# ==============================================================================
$ErrorActionPreference = "Continue"
$RootDir = $PSScriptRoot
Set-Location $RootDir

if (Test-Path "C:\Program Files\qemu") {
    $env:Path += ";C:\Program Files\qemu"
}

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
}

Write-Host "`n=== 1/5 Certificats PKI X.509 (EAP-TLS / PEAP) ===" -ForegroundColor Cyan
python lab/pki/generate_pki.py lab/certs

Write-Host "`n=== 2/5 Demarrage des serveurs FreeRADIUS-01, FreeRADIUS-02 & Moodle (Docker) ===" -ForegroundColor Cyan
docker compose -f lab/docker-compose.yml up -d --build radius-01 radius-02 moodle-mock

Write-Host "`n=== 3/5 Telechargement & Configuration Automatique d'OpenWrt 23.05.5 (LuCI) ===" -ForegroundColor Cyan
python lab/scripts/provision_openwrt_auto.py

Write-Host "`n=== 4/5 Demarrage de l'Interface Graphique FreeRADIUS & du Studio 3D Interactif ===" -ForegroundColor Cyan
$RadiusGuiOpen = Test-NetConnection -ComputerName 127.0.0.1 -Port 18090 -InformationLevel Quiet -WarningAction SilentlyContinue
if (-not $RadiusGuiOpen) {
    Start-Process python -ArgumentList "lab/freeradius_gui/app.py" -WindowStyle Hidden
}

Start-Process python -ArgumentList "studio_3d/serve_studio.py" -WindowStyle Hidden
Start-Sleep -Seconds 2
$StudioUrl = "http://127.0.0.1:18095/"
if (Test-Path "studio_3d/.studio_url.txt") {
    $StudioUrl = (Get-Content "studio_3d/.studio_url.txt" -Raw).Trim()
}

Write-Host "`n=== 5/5 Validation Automatique (12 Tests Pytest) ===" -ForegroundColor Cyan
python -m pytest -v tests/

Write-Host "`n============================================================================" -ForegroundColor Green
Write-Host "  PROJET GROUPE 08 PRET POUR LA PRESENTATION !" -ForegroundColor Green
Write-Host "============================================================================" -ForegroundColor Green
Write-Host "  1. OpenWrt 23.05.5 LuCI (Points d'acces & Pare-feu) : http://127.0.0.1:18088/cgi-bin/luci/"
Write-Host "     -> Identifiant : root   |   Mot de passe : (laisser vide)"
Write-Host "  2. Administration Graphique FreeRADIUS (802.1X/VLAN) : http://127.0.0.1:18090/"
Write-Host "  3. Studio 3D & Motion Interactif Campus UPL          : $StudioUrl"
Write-Host "============================================================================" -ForegroundColor Green

Start-Process "http://127.0.0.1:18088/cgi-bin/luci/"
Start-Process "http://127.0.0.1:18090/"
Start-Process $StudioUrl
