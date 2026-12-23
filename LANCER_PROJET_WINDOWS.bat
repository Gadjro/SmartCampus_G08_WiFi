@echo off
chcp 65001 >nul
title Smart Campus UPL - Groupe 08 (Wi-Fi et Mobilite)
cd /d "%~dp0"
echo ============================================================================
echo   SMART CAMPUS UPL - GROUPE 08 (BROU TRACY ^& ZAO RUTH)
echo   Verification de l'environnement et lancement complet du projet...
echo ============================================================================
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0install_windows.ps1"
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0lancer_projet.ps1"
echo.
echo Appuyez sur une touche pour fermer cette fenetre (les serveurs restent actifs).
pause >nul
