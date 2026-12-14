# Instala las dependencias de la PoC y ejecuta poc_offline.py sobre E02.
# Lo unico que pide es el token de Hugging Face (no se guarda en ningun fichero).
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
$salida = Join-Path $PSScriptRoot "resultados_poc"
New-Item -ItemType Directory -Force -Path $salida | Out-Null
$log = Join-Path $salida "log_instalacion.txt"
Set-Content -Path $log -Value "== Inicio $(Get-Date -Format s) ==" -Encoding UTF8

function Log($texto) { Write-Host $texto -ForegroundColor Cyan; Add-Content -Path $log -Value $texto -Encoding UTF8 }
function Ejecutar($exe, [string[]]$argumentos) {
    Log ">> $exe $($argumentos -join ' ')"
    & $exe @argumentos 2>&1 | ForEach-Object { $l = "$_"; Write-Host $l; Add-Content -Path $log -Value $l -Encoding UTF8 }
    return $LASTEXITCODE
}
function Fallo($texto) { Log "ERROR: $texto"; Log "== Fin con error $(Get-Date -Format s) =="; exit 1 }

# 1. Entorno virtual
$py = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
if (-not (Test-Path $py)) {
    Log "[1/5] Creando entorno virtual .venv"
    $base = $null
    foreach ($v in @("3.12", "3.11")) { & py "-$v" -c "1" 2>$null; if ($LASTEXITCODE -eq 0) { $base = @("py", "-$v"); break } }
    if ($base) { & $base[0] $base[1] -m venv .venv } else { & python -m venv .venv }
    if (-not (Test-Path $py)) { Fallo "No se pudo crear el entorno virtual. Comprueba que Python esta instalado." }
} else { Log "[1/5] Usando el entorno virtual existente" }
Ejecutar $py @("--version") | Out-Null
Ejecutar $py @("-m", "pip", "install", "--upgrade", "pip") | Out-Null

# 2. PyTorch (con CUDA si hay GPU NVIDIA)
$gpu = $false
if (Get-Command nvidia-smi -ErrorAction SilentlyContinue) {
    & nvidia-smi -L 2>$null | ForEach-Object { Log "GPU detectada: $_" }
    if ($LASTEXITCODE -eq 0) { $gpu = $true }
}
Log "[2/5] Instalando PyTorch y dependencias (GPU: $gpu). Puede tardar varios minutos."
# PyTorch se instala en el MISMO comando que el resto, fijando la version CUDA:
# si se instala aparte, pip lo sustituye por una version mas nueva solo-CPU al resolver pyannote.
if ($gpu) {
    $r = Ejecutar $py @("-m", "pip", "install", "torch==2.11.0+cu128", "torchaudio==2.11.0+cu128", "-r", "requirements-poc.txt", "--extra-index-url", "https://download.pytorch.org/whl/cu128")
} else {
    $r = Ejecutar $py @("-m", "pip", "install", "torch", "torchaudio", "-r", "requirements-poc.txt")
}
if ($r -ne 0) { Fallo "Fallo la instalacion de dependencias." }

Log "[3/5] Comprobando PyTorch"
$checkTorch = @'
import torch, torchaudio
print("torch", torch.__version__, "| torchaudio", torchaudio.__version__, "| CUDA disponible:", torch.cuda.is_available())
if torch.cuda.is_available():
    print("GPU:", torch.cuda.get_device_name(0))
'@
$checkTorchPy = Join-Path $salida "comprobar_torch.py"
Set-Content -Path $checkTorchPy -Value $checkTorch -Encoding ASCII
$r = Ejecutar $py @($checkTorchPy)
Remove-Item $checkTorchPy -ErrorAction SilentlyContinue
if ($r -ne 0) { Fallo "PyTorch no se importa correctamente." }

# 4. Token de Hugging Face
Log "[4/5] Token de Hugging Face"
if (-not $env:HF_TOKEN) {
    Write-Host ""
    Write-Host "Se abriran dos paginas en el navegador:" -ForegroundColor Yellow
    Write-Host "  - Acepta las condiciones de pyannote/speaker-diarization-community-1" -ForegroundColor Yellow
    Write-Host "  - Crea (o copia) un token de lectura" -ForegroundColor Yellow
    Start-Process "https://huggingface.co/pyannote/speaker-diarization-community-1"
    Start-Process "https://huggingface.co/settings/tokens"
    $seguro = Read-Host "Pega aqui tu token de Hugging Face (no se mostrara)" -AsSecureString
    $env:HF_TOKEN = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($seguro))
}
$check = @'
import os, sys
from huggingface_hub import whoami, auth_check
t = os.environ["HF_TOKEN"]
try:
    print("Token valido para el usuario:", whoami(token=t)["name"])
except Exception as e:
    print("TOKEN NO VALIDO:", e); sys.exit(2)
try:
    auth_check("pyannote/speaker-diarization-community-1", token=t)
    print("Acceso al modelo pyannote community-1: OK")
except Exception as e:
    print("SIN ACCESO AL MODELO (acepta las condiciones en la web):", type(e).__name__); sys.exit(3)
'@
$checkPy = Join-Path $salida "comprobar_token.py"
Set-Content -Path $checkPy -Value $check -Encoding ASCII
$r = Ejecutar $py @($checkPy)
Remove-Item $checkPy -ErrorAction SilentlyContinue
if ($r -ne 0) { Fallo "Revisa el token o acepta las condiciones del modelo y vuelve a ejecutar." }

# 5. Ejecucion de la PoC
$audio = (Resolve-Path (Join-Path $PSScriptRoot "..\..\..\datos\audio\E02_kaseo_moya.wav")).Path
$torchLib = Join-Path $PSScriptRoot ".venv\Lib\site-packages\torch\lib"
$env:PATH = "$torchLib;$env:PATH"   # DLL de CUDA/cuDNN para faster-whisper
$env:PYTHONIOENCODING = "utf-8"
if ($gpu) { $modelo = "turbo" } else { $modelo = "small" }
Log "[5/5] Ejecutando poc_offline.py con el modelo $modelo sobre $audio"
$r = Ejecutar $py @("poc_offline.py", $audio, "--modelo", $modelo, "--salida", $salida)
if ($r -ne 0 -and $gpu) {
    Log "Fallo en GPU; se repite en CPU con el modelo small"
    $r = Ejecutar $py @("poc_offline.py", $audio, "--modelo", "small", "--dispositivo", "cpu", "--salida", $salida)
}
if ($r -ne 0) { Fallo "poc_offline.py termino con error." }
Log "== Fin correcto $(Get-Date -Format s) =="
Write-Host ""
Write-Host "Listo. Resultados en $salida" -ForegroundColor Green
