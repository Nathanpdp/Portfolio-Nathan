@echo off
rem ------------------------------------------------------------------
rem  Ouvre le portfolio dans le navigateur par defaut, via un petit
rem  serveur local (http://localhost:5173).
rem  Necessaire pour les fenetres de detail des missions et des projets :
rem  en ouvrant index.html par double-clic (file://), Chrome bloque
rem  la lecture des autres pages du site, et les liens ouvrent alors
rem  la page entiere au lieu de la fenetre.
rem  Pour arreter le serveur : fermer la fenetre "Serveur du portfolio".
rem ------------------------------------------------------------------
cd /d "%~dp0"
start "Serveur du portfolio" powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0outils\serve.ps1"
timeout /t 2 /nobreak >nul
start "" "http://localhost:5173/index.html"
