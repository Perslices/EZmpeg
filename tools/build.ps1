$ErrorActionPreference = "Stop"

<#
.SYNOPSIS
    Compila EZmpeg con PyInstaller y genera el .zip para el Release.

.DESCRIPTION
    1. Comprueba que vendor/ffmpeg tenga los binarios (si no, los descarga).
    2. Compila con PyInstaller en modo carpeta (--onedir), que arranca mas
       rapido que --onefile con 200 MB de ffmpeg dentro.
    3. Empaqueta dist/EZmpeg en dist/EZmpeg-<version>-win64.zip.

.EXAMPLE
    powershell -ExecutionPolicy Bypass -File tools/build.ps1
    powershell -ExecutionPolicy Bypass -File tools/build.ps1 -Version 0.2.0
#>

param(
    [string]$Version = "0.1.0"
)

$root = Split-Path $PSScriptRoot -Parent
Set-Location $root

$ffmpeg = Join-Path $root "vendor\ffmpeg\ffmpeg.exe"
$ffprobe = Join-Path $root "vendor\ffmpeg\ffprobe.exe"
if (-not (Test-Path $ffmpeg) -or -not (Test-Path $ffprobe)) {
    Write-Host "Faltan los binarios de ffmpeg. Descargandolos..."
    & (Join-Path $PSScriptRoot "fetch_ffmpeg.ps1")
}

Write-Host "Compilando EZmpeg $Version..."
python -m PyInstaller `
    --noconfirm `
    --clean `
    --windowed `
    --name EZmpeg `
    --add-data "vendor/ffmpeg;vendor/ffmpeg" `
    main.py

if (-not (Test-Path (Join-Path $root "dist\EZmpeg\EZmpeg.exe"))) {
    throw "PyInstaller no genero dist\EZmpeg\EZmpeg.exe"
}

$zip = Join-Path $root "dist\EZmpeg-$Version-win64.zip"
if (Test-Path $zip) { Remove-Item $zip -Force }

Write-Host "Empaquetando $zip ..."
Compress-Archive -Path (Join-Path $root "dist\EZmpeg\*") -DestinationPath $zip

$mb = [math]::Round((Get-Item $zip).Length / 1MB, 1)
Write-Host ""
Write-Host "Listo: $zip ($mb MB)"
Write-Host "Subelo como asset del release con:"
Write-Host "  gh release create v$Version `"$zip`" --title `"EZmpeg v$Version`""
