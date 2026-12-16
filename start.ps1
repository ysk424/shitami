param(
    [int]$Port = 8765,
    [switch]$NoBrowser
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $MyInvocation.MyCommand.Path
$url = "http://127.0.0.1:$Port/"

Write-Host "shitami（下見）を $url で起動します (終了: Ctrl+C)"
if (-not $NoBrowser) {
    Start-Process $url
}

Push-Location $root
try {
    python -m http.server $Port --bind 127.0.0.1
} finally {
    Pop-Location
}
