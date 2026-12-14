# PoC 0.3 en Docker (Windows). Lo unico que pide es el token de Hugging Face (no se guarda en disco).
# Ejecuta tres pasadas sobre E02 para comparar GPU y CPU: gpu_turbo, gpu_small y cpu_small.
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
$imagen = "tfg-poc:0.3"
$salida = Join-Path $PSScriptRoot "resultados_poc"
New-Item -ItemType Directory -Force -Path $salida | Out-Null
$log = Join-Path $salida "log_docker.txt"
Set-Content -Path $log -Value "== Inicio $(Get-Date -Format s) ==" -Encoding UTF8
function Log($t) { Write-Host $t -ForegroundColor Cyan; Add-Content -Path $log -Value $t -Encoding UTF8 }
function Ejecutar($exe, [string[]]$a) {
    Log ">> $exe $($a -join ' ')"
    & $exe @a 2>&1 | ForEach-Object { $l = "$_"; Write-Host $l; Add-Content -Path $log -Value $l -Encoding UTF8 }
    return $LASTEXITCODE
}
function Fallo($t) { Log "ERROR: $t"; Log "== Fin con error $(Get-Date -Format s) =="; exit 1 }

# 1. Docker en marcha
Log "[1/5] Comprobando Docker"
if (-not (Get-Command docker -ErrorAction SilentlyContinue)) { Fallo "Docker no esta instalado. Instala Docker Desktop: https://www.docker.com/products/docker-desktop/" }
& docker info *> $null
if ($LASTEXITCODE -ne 0) {
    $dd = Join-Path $env:ProgramFiles "Docker\Docker\Docker Desktop.exe"
    if (Test-Path $dd) { Log "Arrancando Docker Desktop..."; Start-Process $dd }
    for ($i = 0; $i -lt 36; $i++) { Start-Sleep 5; & docker info *> $null; if ($LASTEXITCODE -eq 0) { break } }
    if ($LASTEXITCODE -ne 0) { Fallo "Docker no responde. Abre Docker Desktop, espera a que diga 'Engine running' y vuelve a ejecutar." }
}

# 2. Imagen
Log "[2/5] Construyendo la imagen $imagen (la primera vez descarga unos 4-5 GB)"
$r = Ejecutar docker @("build", "-t", $imagen, "-f", "docker/Dockerfile", ".")
if ($r -ne 0) { Fallo "Fallo la construccion de la imagen." }

# 3. GPU
Log "[3/5] Comprobando la GPU dentro del contenedor"
$gpu = $false
$r = Ejecutar docker @("run", "--rm", "--gpus", "all", $imagen, "comprobar", "gpu")
if ($r -eq 0 -and (Get-Content $log -Raw) -match "CUDA disponible: True") { $gpu = $true }
else { Log "Sin GPU en Docker: se ejecutara solo en CPU." }

# 4. Token
Log "[4/5] Token de Hugging Face"
if (-not $env:HF_TOKEN) {
    Write-Host ""
    Write-Host "Se abriran dos paginas: acepta las condiciones de pyannote/speaker-diarization-community-1" -ForegroundColor Yellow
    Write-Host "y crea (o copia) un token de lectura." -ForegroundColor Yellow
    Start-Process "https://huggingface.co/pyannote/speaker-diarization-community-1"
    Start-Process "https://huggingface.co/settings/tokens"
    $s = Read-Host "Pega aqui tu token de Hugging Face (no se mostrara)" -AsSecureString
    $env:HF_TOKEN = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
}
$r = Ejecutar docker @("run", "--rm", "-e", "HF_TOKEN", $imagen, "comprobar", "token")
if ($r -ne 0) { Fallo "Revisa el token o acepta las condiciones del modelo y vuelve a ejecutar." }

# 5. Pasadas
$audioDir = (Resolve-Path (Join-Path $PSScriptRoot "..\..\..\datos\audio")).Path
$comunes = @("run", "--rm", "-e", "HF_TOKEN", "-v", "${audioDir}:/datos/audio:ro", "-v", "${salida}:/salida", "-v", "tfg-modelos:/modelos")
$pasadas = @()
if ($gpu) { $pasadas += ,@("gpu_turbo", "turbo", "cuda"); $pasadas += ,@("gpu_small", "small", "cuda") }
$pasadas += ,@("cpu_small", "small", "cpu")
$ok = 0
foreach ($p in $pasadas) {
    Log "[5/5] Pasada $($p[0]): modelo $($p[1]) en $($p[2])"
    $extra = @()
    if ($p[2] -eq "cuda") { $extra = @("--gpus", "all") }
    $a = $comunes + $extra + @($imagen, "/datos/audio/E02_kaseo_moya.wav", "--modelo", $p[1], "--dispositivo", $p[2], "--salida", "/salida/$($p[0])")
    $r = Ejecutar docker $a
    if ($r -eq 0) { $ok++ } else { Log "La pasada $($p[0]) termino con error (se continua con la siguiente)." }
}
if ($ok -eq 0) { Fallo "Ninguna pasada termino bien." }
Log "== Fin correcto ($ok de $($pasadas.Count) pasadas) $(Get-Date -Format s) =="
Write-Host ""
Write-Host "Listo. Resultados en $salida" -ForegroundColor Green
