# ==============================================================================
# Installateur Automatique Windows — Smart Campus UPL (Groupe 08 : Wi-Fi & Mobilité)
# Vérifie et installe Python 3, Docker Desktop, QEMU (pour OpenWrt LuCI) et .env
# ==============================================================================
$ErrorActionPreference = "Continue"
$RootDir = $PSScriptRoot
Set-Location $RootDir

Write-Host "=== 1/5 Verification de Python 3 ===" -ForegroundColor Cyan
if (-not (Get-Command python -ErrorAction SilentlyContinue)) {
    Write-Host "Installation automatique de Python 3.12 via winget..." -ForegroundColor Yellow
    winget install -e --id Python.Python.3.12 --accept-package-agreements --accept-source-agreements
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
} else {
    python --version
}

Write-Host "=== 2/5 Verification de Docker Desktop (FreeRADIUS & Moodle) ===" -ForegroundColor Cyan
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) {
    Write-Host "Installation automatique de Docker Desktop via winget..." -ForegroundColor Yellow
    winget install -e --id Docker.DockerDesktop --accept-package-agreements --accept-source-agreements
    $env:Path = [System.Environment]::GetEnvironmentVariable("Path","Machine") + ";" + [System.Environment]::GetEnvironmentVariable("Path","User")
    Write-Host "IMPORTANT : Assurez-vous que Docker Desktop est ouvert et demarre." -ForegroundColor Yellow
} else {
    docker --version
}

Write-Host "=== 3/5 Verification de QEMU (Machine Virtuelle OpenWrt 23.05.5 LuCI) ===" -ForegroundColor Cyan
$QemuExe = "C:\Program Files\qemu\qemu-system-x86_64.exe"
if ((-not (Get-Command qemu-system-x86_64 -ErrorAction SilentlyContinue)) -and (-not (Test-Path $QemuExe))) {
    Write-Host "Installation automatique de QEMU via winget..." -ForegroundColor Yellow
    winget install -e --id SoftwareFreedomConservancy.QEMU --accept-package-agreements --accept-source-agreements
}
if (Test-Path "C:\Program Files\qemu") {
    $env:Path += ";C:\Program Files\qemu"
}

Write-Host "=== 4/5 Installation des dependances Python ===" -ForegroundColor Cyan
python -m pip install --quiet --upgrade pip
python -m pip install --quiet -r requirements.txt

Write-Host "=== 5/5 Preparation du fichier .env ===" -ForegroundColor Cyan
if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Fichier .env cree automatiquement." -ForegroundColor Green
} else {
    Write-Host "Fichier .env pret." -ForegroundColor Green
}

Write-Host "`n[OK] Environnement Windows pret !" -ForegroundColor Green
