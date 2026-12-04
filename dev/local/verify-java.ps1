# Use the reviewed Windows JDK for this invocation only.
$ErrorActionPreference = 'Stop'
$root = (Resolve-Path (Join-Path $PSScriptRoot '../..')).Path
$record = Get-Content -Raw -LiteralPath (Join-Path $root 'security/evidence/iot-wo-02-c/temurin-21-2026-10-22.json') | ConvertFrom-Json
$jdk = Join-Path $env:LOCALAPPDATA "EdgePulse/toolchains/temurin-$($record.version)/selected/jdk-$($record.version)"
$java = Join-Path $jdk 'bin/java.exe'
if (!(Test-Path -LiteralPath $java -PathType Leaf)) {
    throw "Install the verified EdgePulse JDK first. See dev/local/README.md."
}
$release = Get-Content -LiteralPath (Join-Path $jdk 'release')
if ($release -notcontains 'IMPLEMENTOR="Eclipse Adoptium"' -or
    $release -notcontains ('JAVA_RUNTIME_VERSION="' + $record.version + '-LTS"')) {
    throw 'The selected JDK does not match the reviewed Temurin runtime.'
}
$oldHome = $env:JAVA_HOME
$oldPath = $env:PATH
try {
    $env:JAVA_HOME = $jdk
    $env:PATH = (Join-Path $jdk 'bin') + ';' + $oldPath
    & mvn -version
    if ($LASTEXITCODE) { throw 'Cannot identify Maven' }
    & mvn -B -f (Join-Path $root 'pom.xml') verify
    if ($LASTEXITCODE) { throw "Maven verify failed with exit code $LASTEXITCODE" }
} finally {
    $env:JAVA_HOME = $oldHome
    $env:PATH = $oldPath
}
