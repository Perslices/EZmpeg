$ErrorActionPreference = "Stop"

<#
.SYNOPSIS
    Descarga ffmpeg y ffprobe en vendor/ffmpeg para compilar EZmpeg desde cero.

.DESCRIPTION
    Los binarios no se incluyen en el repositorio porque superan el límite de
    100 MB por archivo de GitHub. Este script los descarga desde el build
    oficial de gyan.dev, verifica su hash SHA-256 y los coloca en la carpeta
    que espera ezmpeg/binaries.py.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools/fetch_ffmpeg.ps1
#>

$root = Split-Path $PSScriptRoot -Parent
$target = Join-Path $root "vendor\ffmpeg"
$ffmpegPath = Join-Path $target "ffmpeg.exe"
$ffprobePath = Join-Path $target "ffprobe.exe"

if ((Test-Path $ffmpegPath) -and (Test-Path $ffprobePath)) {
    Write-Host "ffmpeg y ffprobe ya estan en vendor/ffmpeg; nada que hacer."
    exit 0
}

$manifestPath = Join-Path $PSScriptRoot "ffmpeg-manifest.json"
$manifest = Get-Content $manifestPath -Raw | ConvertFrom-Json

Write-Host "Descargando ffmpeg $($manifest.version)..."
Write-Host "  $($manifest.url)"

$zip = Join-Path $env:TEMP "ezmpeg-ffmpeg-$($manifest.version).zip"
$work = Join-Path $env:TEMP "ezmpeg-ffmpeg-extract"

if (Test-Path $work) { Remove-Item $work -Recurse -Force }
New-Item -ItemType Directory -Force (Split-Path $zip) | Out-Null

Invoke-WebRequest -Uri $manifest.url -OutFile $zip -UseBasicParsing
Write-Host "Verificando SHA-256..."

$expected = $manifest.sha256.ToLower()
if ($expected -eq "PENDIENTE") {
    Write-Warning "El manifiesto no tiene un hash fijado."
    $actual = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower()
    Write-Host "Hash del archivo descargado: $actual"
    Write-Host "Copialo en tools/ffmpeg-manifest.json para fijar esta version."
} else {
    $actual = (Get-FileHash $zip -Algorithm SHA256).Hash.ToLower()
    if ($actual -ne $expected) {
        Remove-Item $zip -Force
        throw "El hash no coincide. Esperado: $expected / Obtenido: $actual"
    }
    Write-Host "Hash correcto."
}

Write-Host "Extrayendo..."
Expand-Archive -Path $zip -DestinationPath $work -Force
$binDir = Get-ChildItem $work -Directory | Select-Object -First 1

New-Item -ItemType Directory -Force $target | Out-Null
Copy-Item (Join-Path $binDir.FullName "bin\ffmpeg.exe")  $target -Force
Copy-Item (Join-Path $binDir.FullName "bin\ffprobe.exe") $target -Force

$license = Join-Path $binDir.FullName "LICENSE"
if (Test-Path $license) {
    Copy-Item $license (Join-Path $target "LICENSE.txt") -Force
}

Remove-Item $zip, $work -Recurse -Force

Write-Host ""
Write-Host "Listo: ffmpeg $($manifest.version) instalado en vendor/ffmpeg"
Write-Host "Ahora puedes ejecutar:  python main.py"
Write-Host "O compilar:             powershell -File tools/build.ps1"
