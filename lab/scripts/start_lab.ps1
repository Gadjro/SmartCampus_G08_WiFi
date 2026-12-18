# ==============================================================================
# Lancement portable sous Windows (PowerShell + Docker Desktop)
# Smart Campus UPL — Groupe 08
# ==============================================================================
$ErrorActionPreference = "Stop"
$RootDir = Resolve-Path (Join-Path $PSScriptRoot "..\..")
Set-Location $RootDir

if (-not (Test-Path ".env")) {
    Write-Host "[INIT] Création de .env depuis .env.example..." -ForegroundColor Cyan
    Copy-Item ".env.example" ".env"
}

Write-Host "[LAB] Démarrage de la stack Docker Smart Campus UPL (Groupe 08)..." -ForegroundColor Green
docker compose -f lab/docker-compose.yml up -d --build
docker compose -f lab/docker-compose.yml ps
Write-Host "[LAB] Prêt ! Lancez les tests avec : python -m pytest -v tests/" -ForegroundColor Green
