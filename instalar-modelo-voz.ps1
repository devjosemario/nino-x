$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$modelDir = Join-Path $root 'vosk-model-small-pt-0.3'
$modelFile = Join-Path $modelDir 'final.mdl'
if (Test-Path -LiteralPath $modelFile) {
    Write-Host 'Modelo Vosk já está instalado.'
    exit 0
}
$url = 'https://alphacephei.com/vosk/models/vosk-model-small-pt-0.3.zip'
$temp = Join-Path ([System.IO.Path]::GetTempPath()) ('nino-vos-model-' + [guid]::NewGuid().ToString('N'))
$archive = Join-Path $temp 'vosk-model-small-pt-0.3.zip'
New-Item -ItemType Directory -Path $temp | Out-Null
try {
    Write-Host 'Baixando o modelo Vosk em português (~31 MB)...'
    Invoke-WebRequest -Uri $url -OutFile $archive
    Expand-Archive -LiteralPath $archive -DestinationPath $root -Force
    if (-not (Test-Path -LiteralPath $modelFile)) {
        throw 'O arquivo do modelo não apareceu após a extração.'
    }
    Write-Host 'Modelo Vosk instalado. Reinicie o Nino X Beta para habilitar o microfone.'
}
finally {
    if (Test-Path -LiteralPath $temp) {
        Remove-Item -LiteralPath $temp -Recurse -Force -ErrorAction SilentlyContinue
    }
}
