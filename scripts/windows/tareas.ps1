# Tareas del proyecto en Windows con Docker (ADR-001). Es el punto de entrada versionado para Windows.
# Uso: powershell -ExecutionPolicy Bypass -File scripts\windows\tareas.ps1 -Accion <accion> [-Fragmentos E02,E05] [-Solo <regex>]
# Acciones: instalar | pruebas | preanotar | todo | comparativas | s1final | youtube_buscar | youtube_descargar | candidatos
# Registro de cada accion en D:\TFG\datos\logs\<accion>.txt. Los .bat de doble clic que lo llaman son locales y no se versionan.
param([Parameter(Mandatory = $true)][ValidateSet("instalar", "pruebas", "preanotar", "todo", "comparativas", "s1final", "youtube_buscar", "youtube_descargar", "candidatos")][string]$Accion,
      [string]$Solo = "",
      [string[]]$Fragmentos = @("E01", "E02", "E03", "E04", "E05", "E06", "E07", "E08", "E09", "E10"))
$ErrorActionPreference = "Continue"
$repo = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
Set-Location $repo
$datos = (Resolve-Path (Join-Path $repo "..\..\datos")).Path
$logs = Join-Path $datos "logs"
New-Item -ItemType Directory -Force -Path $logs | Out-Null
$log = Join-Path $logs "$Accion.txt"
Set-Content -Path $log -Value "== Inicio $Accion $(Get-Date -Format s) ==" -Encoding UTF8
function Log($t) { Write-Host $t -ForegroundColor Cyan; Add-Content -Path $log -Value $t -Encoding UTF8 }
function Ejecutar([string[]]$a) {
    Log ">> docker $($a -join ' ')"
    & docker @a 2>&1 | ForEach-Object { $l = "$_"; Write-Host $l; Add-Content -Path $log -Value $l -Encoding UTF8 }
    return $LASTEXITCODE
}
function Fin($ok) {
    if ($ok) { Log "== Fin correcto $(Get-Date -Format s) ==" } else { Log "== Fin con error $(Get-Date -Format s) ==" }
    exit ([int](-not $ok))
}

& docker info *> $null
if ($LASTEXITCODE -ne 0) {
    $dd = Join-Path $env:ProgramFiles "Docker\Docker\Docker Desktop.exe"
    if (Test-Path $dd) { Log "Arrancando Docker Desktop..."; Start-Process $dd }
    for ($i = 0; $i -lt 36; $i++) { Start-Sleep 5; & docker info *> $null; if ($LASTEXITCODE -eq 0) { break } }
    if ($LASTEXITCODE -ne 0) { Log "ERROR: Docker no responde. Abre Docker Desktop y vuelve a intentarlo."; Fin $false }
}

function PedirToken {
    $fichero = Join-Path $repo ".env"
    if (-not $env:HF_TOKEN -and (Test-Path $fichero)) {
        $linea = Get-Content $fichero | Where-Object { $_ -match '^\s*HF_TOKEN\s*=\s*\S+' } | Select-Object -First 1
        if ($linea) { $env:HF_TOKEN = ($linea -split '=', 2)[1].Trim().Trim('"').Trim("'") ; Log "Token leido de .env" }
    }
    if (-not $env:HF_TOKEN) {
        $s = Read-Host "Pega tu token de Hugging Face (el mismo de la PoC; no se mostrara ni se guarda)" -AsSecureString
        $env:HF_TOKEN = [Runtime.InteropServices.Marshal]::PtrToStringAuto([Runtime.InteropServices.Marshal]::SecureStringToBSTR($s))
    }
}

if ($Accion -eq "todo") {
    PedirToken
    Log "Token recibido. A partir de aqui no hace falta hacer nada: puede tardar 30-45 minutos."
    Log "[1/4] Construyendo la imagen (la primera vez tarda 10-15 minutos)"
    if ((Ejecutar @("compose", "build")) -ne 0) { Fin $false }
    Log "[2/4] Comprobando el equipo y la GPU dentro del contenedor"
    Ejecutar @("compose", "run", "--rm", "app", "asistente", "info") | Out-Null
    Log "[3/4] Ejecutando los tests"
    if ((Ejecutar @("compose", "run", "--rm", "pruebas")) -ne 0) { Fin $false }
    Log "[4/4] Pre-anotando $($Fragmentos -join ', ') con Whisper large-v3 + pyannote"
    $a = @("compose", "run", "--rm", "-e", "HF_TOKEN", "app", "asistente", "referencias", "preanotar") + $Fragmentos
    Fin ((Ejecutar $a) -eq 0)
}

if ($Accion -eq "instalar") {
    Log "[1/3] Construyendo la imagen (la primera vez tarda 10-15 minutos)"
    if ((Ejecutar @("compose", "build")) -ne 0) { Fin $false }
    Log "[2/3] Comprobando el equipo y la GPU dentro del contenedor"
    Ejecutar @("compose", "run", "--rm", "app", "asistente", "info") | Out-Null
    Log "[3/3] Ejecutando los tests"
    Fin ((Ejecutar @("compose", "run", "--rm", "pruebas")) -eq 0)
}
if ($Accion -eq "pruebas") { Fin ((Ejecutar @("compose", "run", "--rm", "pruebas")) -eq 0) }

if ($Accion -eq "preanotar") {
    PedirToken
    Log "Pre-anotando $($Fragmentos -join ', ') con Whisper large-v3 + pyannote (unos 2-3 minutos por fragmento)"
    $a = @("compose", "run", "--rm", "-e", "HF_TOKEN", "app", "asistente", "referencias", "preanotar") + $Fragmentos
    Fin ((Ejecutar $a) -eq 0)
}

if ($Accion -eq "comparativas") {
    # Tarjetas 1.1 (ASR) y 1.2 (diarizacion): cada candidato sobre los fragmentos con referencia revisada,
    # en modo acelerado con latencia simulada a partir del computo medido (ver evaluacion/cronometro.py).
    # Un candidato que falle no detiene a los demas; el resumen final indica cuales fallaron.
    if ($PSBoundParameters.ContainsKey("Fragmentos") -eq $false) { $Fragmentos = @("E02", "E05", "E07") }
    PedirToken
    Log "Comparativas S1 sobre $($Fragmentos -join ', '). No hace falta hacer nada: tarda en torno a 1,5 horas."
    Log "[1/4] Actualizando la imagen (anade Vosk; unos minutos)"
    if ((Ejecutar @("compose", "build")) -ne 0) { Fin $false }
    Log "[2/4] Tests"
    if ((Ejecutar @("compose", "run", "--rm", "pruebas")) -ne 0) { Fin $false }
    Log "[3/4] Descargando los modelos de Vosk en castellano (1,4 GB la primera vez)"
    Ejecutar @("compose", "run", "--rm", "app", "asistente", "modelos") | Out-Null
    $candidatos = @(
        @("whisper-vad-turbo", "ninguno", ""),
        @("whisper-la2-turbo", "ninguno", ""),
        @("whisper-la2-small", "ninguno", ""),
        @("whisper-la2-large-v3", "ninguno", ""),
        @("vosk-small-es-0.42", "ninguno", ""),
        @("vosk-es-0.42", "ninguno", ""),
        @("ninguno", "huella", ""),
        @("ninguno", "agrupamiento", ""),
        @("ninguno", "pyannote-offline", ""),
        @("whisper-la2-turbo", "ninguno", "--agc"),
        @("ninguno", "huella", "--agc")
    )
    $fallos = @()
    $i = 0
    if ($Solo) { $candidatos = @($candidatos | Where-Object { "$($_[0]) $($_[1]) $($_[2])" -match $Solo }) }
    foreach ($c in $candidatos) {
        $i++
        Log "[4/4] Candidato $i/$($candidatos.Count): ASR=$($c[0]) diarizador=$($c[1]) $($c[2])"
        $a = @("compose", "run", "--rm", "-e", "HF_TOKEN", "app", "asistente", "evaluar") + $Fragmentos +
             @("--asr", $c[0], "--diarizador", $c[1], "--acelerado")
        if ($c[2]) { $a += $c[2] }
        if ((Ejecutar $a) -ne 0) { $fallos += "$($c[0])/$($c[1]) $($c[2])" }
    }
    if ($fallos.Count -gt 0) { Log "Candidatos con error: $($fallos -join '; ')" } else { Log "Todos los candidatos terminaron bien" }
    Fin $true
}

if ($Accion -eq "s1final") {
    # Cierre de 1.1/1.2: (1) repite Whisper LocalAgreement-2 turbo tras corregir el contexto que se
    # le pasaba (borraba palabras); (2) prueba en TIEMPO REAL la combinacion elegida (ASR + diarizacion
    # a la vez en la misma GPU), que es la medida de latencia definitiva para RNF-04.
    if ($PSBoundParameters.ContainsKey("Fragmentos") -eq $false) { $Fragmentos = @("E02", "E05", "E07") }
    PedirToken
    Log "Cierre S1 sobre $($Fragmentos -join ', '). No hace falta hacer nada: tarda en torno a 1 hora."
    Log "[1/3] Tests"
    if ((Ejecutar @("compose", "run", "--rm", "pruebas")) -ne 0) { Fin $false }
    Log "[2/3] Whisper LocalAgreement-2 turbo corregido (acelerado, latencia simulada)"
    $a = @("compose", "run", "--rm", "-e", "HF_TOKEN", "app", "asistente", "evaluar") + $Fragmentos + @("--asr", "whisper-la2-turbo", "--diarizador", "ninguno", "--acelerado")
    if ((Ejecutar $a) -ne 0) { Fin $false }
    Log "[3/3] Combinacion completa en tiempo real: whisper-la2-turbo + huella con control de ganancia (dura lo que el audio, unos 40 min)"
    $a = @("compose", "run", "--rm", "-e", "HF_TOKEN", "app", "asistente", "evaluar") + $Fragmentos + @("--asr", "whisper-la2-turbo", "--diarizador", "huella", "--agc")
    if ((Ejecutar $a) -ne 0) { Fin $false }
    Fin $true
}

if ($Accion -eq "youtube_buscar" -or $Accion -eq "youtube_descargar") {
    # Tarjeta 0.5 (dataset): busqueda y descarga de audio de YouTube con yt-dlp en un contenedor aparte.
    # buscar -> datos\busqueda_youtube.tsv ; descargar -> lee datos\descargas_youtube.txt ("E07 https://...") y guarda en datos\originales\
    $herr = Join-Path $repo "dataset\herramientas"
    if ((Ejecutar @("build", "-q", "-t", "tfg-dataset-youtube", $herr)) -ne 0) { Fin $false }
    $orden = if ($Accion -eq "youtube_buscar") { "buscar" } else { "descargar" }
    Fin ((Ejecutar @("run", "--rm", "-v", "$($datos):/datos", "tfg-dataset-youtube", $orden)) -eq 0)
}

if ($Accion -eq "candidatos") {
    # Analisis de audios candidatos al dataset (sustitucion de E09, 17/12): convierte datos\originales\CAND*_youtube.webm
    # a WAV 16 kHz en datos\candidatos\ y los diariza con pyannote (hasta 6 voces) para ver voces, reparto y continuidad.
    PedirToken
    $conv = 'mkdir -p /datos/candidatos && for f in /datos/originales/CAND*_youtube.webm; do b=$(basename $f _youtube.webm); [ -f /datos/candidatos/$b.wav ] || ffmpeg -loglevel error -i $f -vn -ac 1 -ar 16000 -c:a pcm_s16le /datos/candidatos/$b.wav; done'
    if ((Ejecutar @("compose", "run", "--rm", "--entrypoint", "bash", "app", "-c", $conv)) -ne 0) { Fin $false }
    Fin ((Ejecutar @("compose", "run", "--rm", "-e", "HF_TOKEN", "app", "bash", "-c", "python /app/docs/tfg/herramientas/analizar_candidatos.py /datos/candidatos/*.wav")) -eq 0)
}
