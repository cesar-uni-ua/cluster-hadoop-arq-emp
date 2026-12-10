$ErrorActionPreference = "Stop"

Write-Host ""
Write-Host "============================================"
Write-Host " APPMETRICS - EXPORTACION DE RESULTADOS"
Write-Host "============================================"

$projectRoot = Split-Path -Parent $PSScriptRoot
$resultsDirectory = Join-Path $projectRoot "results"

$hadoop = "/opt/hadoop-3.2.1/bin/hdfs"

$exports = @(
    @{
        HdfsPath = "/appmetrics/output/response_time_by_device"
        FileName = "response_time_by_device.txt"
    },
    @{
        HdfsPath = "/appmetrics/output/activity_by_age"
        FileName = "activity_by_age.txt"
    },
    @{
        HdfsPath = "/appmetrics/output/purchase_by_profile"
        FileName = "purchase_by_profile.txt"
    },
    @{
        HdfsPath = "/appmetrics/output/event_frequency"
        FileName = "event_frequency.txt"
    }
)

New-Item -ItemType Directory -Force -Path $resultsDirectory | Out-Null

foreach ($export in $exports) {

    $hdfsPath = $export.HdfsPath
    $localPath = Join-Path $resultsDirectory $export.FileName

    Write-Host ""
    Write-Host "[INFO] Exportando $($export.FileName)..."

    docker compose exec -T master $hadoop dfs -test -e $hdfsPath

    if ($LASTEXITCODE -ne 0) {
        throw "[ERROR] No existe el resultado en HDFS: $hdfsPath"
    }

    $temporaryPath = "$localPath.tmp"

    if (Test-Path $temporaryPath) {
        Remove-Item $temporaryPath -Force
    }

    docker compose exec -T master $hadoop dfs -cat "$hdfsPath/part-*" |
        Set-Content -Path $temporaryPath -Encoding utf8

    if ($LASTEXITCODE -ne 0) {
        Remove-Item $temporaryPath -Force -ErrorAction SilentlyContinue
        throw "[ERROR] Fallo la descarga de $hdfsPath"
    }

    Move-Item -Path $temporaryPath -Destination $localPath -Force

    Write-Host "[OK] Guardado en: $localPath"
}

Write-Host ""
Write-Host "============================================"
Write-Host " EXPORTACION COMPLETADA"
Write-Host "============================================"
Write-Host "Directorio: $resultsDirectory"
