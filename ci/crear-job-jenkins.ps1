<#
.SYNOPSIS
    Crea (o actualiza) el job Adopet-CajaNegra en Jenkins y lanza un build.

.DESCRIPTION
    Necesita un API token del usuario administrador de Jenkins:
    Jenkins -> tu usuario (arriba a la derecha) -> Security -> API Token ->
    Add new Token -> Generate.

    Los plugins que usa el Jenkinsfile (cucumber-reports, htmlpublisher,
    junit, timestamper) ya los instala ci/jenkins/setup-jenkins.ps1 del
    proyecto Adopet.

.EXAMPLE
    .\ci\crear-job-jenkins.ps1 -JenkinsUser jenkins -JenkinsToken 11abc...
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)] [string] $JenkinsUser,
    [Parameter(Mandatory = $true)] [string] $JenkinsToken,
    [string] $JenkinsUrl = 'http://localhost:8080',
    [string] $JobName    = 'Adopet-CajaNegra',
    [string] $RepoUrl    = 'https://github.com/DiegoVZ1305/adopet-caja-negra.git',
    [string] $Branch     = 'main',
    [switch] $SkipBuild
)

$ErrorActionPreference = 'Stop'
$JenkinsUrl = $JenkinsUrl.TrimEnd('/')

$basic   = 'Basic ' + [Convert]::ToBase64String([Text.Encoding]::ASCII.GetBytes("${JenkinsUser}:${JenkinsToken}"))
$headers = @{ Authorization = $basic }

# CSRF: Jenkins pide un "crumb" en los POST.
try {
    $c = Invoke-RestMethod -Uri "$JenkinsUrl/crumbIssuer/api/json" -Headers $headers -UseBasicParsing
    $headers[$c.crumbRequestField] = $c.crumb
} catch {
    Write-Verbose 'Sin crumb issuer; se sigue sin CSRF token.'
}

$plantilla = Join-Path $PSScriptRoot 'job-config.xml'
$config = (Get-Content $plantilla -Raw -Encoding UTF8).Replace('@@REPO_URL@@', $RepoUrl).Replace('@@BRANCH@@', $Branch)
$bytes  = [Text.Encoding]::UTF8.GetBytes($config)

$existe = $true
try {
    Invoke-WebRequest -Uri "$JenkinsUrl/job/$JobName/api/json" -Headers $headers -UseBasicParsing | Out-Null
} catch {
    $existe = $false
}

if ($existe) {
    Write-Host "==> Actualizando el job $JobName" -ForegroundColor Cyan
    Invoke-WebRequest -Uri "$JenkinsUrl/job/$JobName/config.xml" -Method POST -Headers $headers `
        -Body $bytes -ContentType 'application/xml' -UseBasicParsing | Out-Null
} else {
    Write-Host "==> Creando el job $JobName" -ForegroundColor Cyan
    Invoke-WebRequest -Uri "$JenkinsUrl/createItem?name=$JobName" -Method POST -Headers $headers `
        -Body $bytes -ContentType 'application/xml' -UseBasicParsing | Out-Null
}

if (-not $SkipBuild) {
    # El primer build de un job con parametros solo lee el Jenkinsfile; los
    # siguientes ya muestran "Build with Parameters".
    Write-Host '==> Lanzando un build' -ForegroundColor Cyan
    Invoke-WebRequest -Uri "$JenkinsUrl/job/$JobName/build" -Method POST -Headers $headers `
        -UseBasicParsing -MaximumRedirection 0 -ErrorAction SilentlyContinue | Out-Null
}

Write-Host "Listo: $JenkinsUrl/job/$JobName/" -ForegroundColor Green
