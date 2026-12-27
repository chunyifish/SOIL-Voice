param([Parameter(Mandatory=$true)][ValidateSet('Local','Cloud')][string]$Variant)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$target = Join-Path $root "outputs\installer-test-v0.1.2-$Variant"
$exe = Join-Path $target 'Uninstall.exe'
if (-not (Test-Path -LiteralPath $exe)) { throw 'Test installation missing' }
$marker = Join-Path $target 'user-file-preservation-test.txt'
Set-Content -LiteralPath $marker -Value 'preserve' -Encoding UTF8
$env:SOIL_VOICE_INSTALL_TEST = '1'
$process = Start-Process -FilePath $exe -ArgumentList '/S' -Wait -PassThru -WindowStyle Hidden
if ($process.ExitCode -ne 0) { throw "Uninstaller failed: $($process.ExitCode)" }
for ($i=0; $i -lt 20 -and (Test-Path -LiteralPath (Join-Path $target 'resources\app.asar')); $i++) { Start-Sleep -Milliseconds 500 }
if (Test-Path -LiteralPath (Join-Path $target 'resources\app.asar')) { throw 'Program was not removed' }
if (-not (Test-Path -LiteralPath $marker)) { throw 'Unrelated user file was removed' }
Write-Output "PASS $Variant uninstall removed application and preserved unrelated file"
