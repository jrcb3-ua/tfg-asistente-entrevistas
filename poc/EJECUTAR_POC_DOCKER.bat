@echo off
rem Doble clic: PoC 0.3 en Docker (GPU si hay, si no CPU). Solo pide el token de Hugging Face.
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0ejecutar_docker.ps1"
pause
