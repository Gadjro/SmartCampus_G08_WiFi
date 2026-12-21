# ==============================================================================
# Installateur Windows 1-Clic — Smart Campus UPL (Groupe 08 : Wi-Fi & Mobilité)
# Installe Python, Docker Desktop (si absent), les librairies Python et .env
# Exécuter dans PowerShell : .\install_windows.ps1
# ==============================================================================
$ErrorActionPreference = "Stop"
$RootDir = $PSScriptRoot
Set-Location $RootDir

Write-Host "=== 1/4 Vérification de Python 3 ===" -ForegroundColor Cyan
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Installation de Python 3 via winget..." -ForegroundColor Yellow
    winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
} else {
    python --version
}

Write-Host "=== 2/4 Vérification de Docker Desktop ===" -ForegroundColor Cyan
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "Installation de Docker Desktop via winget..." -ForegroundColor Yellow
    winget install -e --id Docker.DockerDesktop --accept-package-agreements --accept-source-agreements
    Write-Host "IMPORTANT : Démarrez Docker Desktop une fois l'installation terminée avant de lancer .\lancer_projet.ps1" -ForegroundColor Yellow
} else {
    docker --version
}

Write-Host "=== 3/4 Installation des dépendances Python ===" -ForegroundColor Cyan
python -m pip install --upgrade pip
python -m pip install -r requirements.txt

Write-Host "=== 4/4 Préparation du fichier .env (secrets locaux) ===" -ForegroundColor Cyan
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host ".env créé depuis .env.example" -ForegroundColor Green
} else {
    Write-Host ".env déjà présent." -ForegroundColor Green
}

Write-Host "`n[SUCCÈS] Toutes les dépendances sont installées ! Lancez maintenant : .\lancer_projet.ps1" -ForegroundColor Green
