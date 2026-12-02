<#
.SYNOPSIS
    Ejecuta las pruebas de caja negra contra la URL de Adopet y deja los reportes.

.PARAMETER Url
    Donde corre la app web. Si se omite, se usa BASE_URL del archivo .env.

.PARAMETER Solo
    "unitarias", "escenarios" o "todo" (por defecto).

.PARAMETER Visible
    Abre el navegador a la vista y va mas lento (para una demostracion).

.EXAMPLE
    .\correr.ps1 -Url http://192.168.1.20:8090

.EXAMPLE
    .\correr.ps1 -Url http://192.168.1.20:8090 -Solo escenarios -Visible
#>
[CmdletBinding()]
param(
    [string] $Url,
    [ValidateSet('todo', 'unitarias', 'escenarios')]
    [string] $Solo = 'todo',
    [switch] $Visible
)

Push-Location $PSScriptRoot
try {
    if (-not (Test-Path .venv)) {
        Write-Host '==> Primera vez: instalando pytest, pytest-bdd y Playwright' -ForegroundColor Cyan
        python -m venv .venv
        .\.venv\Scripts\python -m pip install -q -r requirements.txt
        .\.venv\Scripts\python -m playwright install chromium
    }

    $argumentos = @(
        '--html=reportes/reporte.html', '--self-contained-html',
        '--cucumberjson=reportes/cucumber.json'
    )
    if ($Url)           { $argumentos += "--base-url=$Url" }
    if ($Solo -ne 'todo') { $argumentos += @('-m', $Solo) }
    if ($Visible)       { $argumentos += @('--headed', '--slowmo=300') }

    .\.venv\Scripts\python -m pytest @argumentos
    $codigo = $LASTEXITCODE

    Write-Host ''
    Write-Host "Reporte HTML:  $PSScriptRoot\reportes\reporte.html" -ForegroundColor DarkGray
    Write-Host "Cucumber JSON: $PSScriptRoot\reportes\cucumber.json" -ForegroundColor DarkGray
    exit $codigo
}
finally {
    Pop-Location
}
