@echo off
rem Herramienta del dataset (tarjeta 0.5). Usa Docker; no instala nada en Windows.
cd /d "%~dp0"
for %%I in ("%~dp0..\..\..\..\datos") do set "DATOS=%%~fI"
docker build -q -t tfg-dataset-youtube . || goto :error
docker run --rm -v "%DATOS%:/datos" tfg-dataset-youtube descargar > "%DATOS%\log_youtube_descargar.txt" 2>&1
if errorlevel 1 goto :error
echo Listo. Registro en D:\TFG\datos\log_youtube_descargar.txt
pause
exit /b 0
:error
echo Ha habido un error. Revisa D:\TFG\datos\log_youtube_descargar.txt
pause
