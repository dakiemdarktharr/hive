$ErrorActionPreference = 'Stop'
$paperDir = Join-Path $PSScriptRoot '../paper'
Push-Location $paperDir
try {
    Copy-Item vendor/ijcai27/ijcai27.sty . -Force
    Copy-Item vendor/ijcai27/named.bst . -Force
    New-Item -ItemType Directory build -Force | Out-Null
    tectonic named.tex --outdir build --keep-logs
    if ($LASTEXITCODE -ne 0) { throw 'Named draft compile failed' }
    tectonic anonymous.tex --outdir build --keep-logs
    if ($LASTEXITCODE -ne 0) { throw 'Anonymous draft compile failed' }
} finally { Pop-Location }
