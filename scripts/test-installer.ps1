param([Parameter(Mandatory=$true)][ValidateSet('Local','Cloud')][string]$Variant)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$target = Join-Path $root "outputs\installer-test-v0.1.1-$Variant"
if (Test-Path -LiteralPath $target) { throw "Test folder already exists: $target" }
$env:SOIL_VOICE_INSTALL_TEST = '1'
$setup = Join-Path $root "outputs\SOIL-Voice-$Variant-Setup-v0.1.1.exe"
$process = Start-Process -FilePath $setup -ArgumentList @('/S', "/D=$target") -Wait -PassThru -WindowStyle Hidden
if ($process.ExitCode -ne 0) { throw "Installer failed: $($process.ExitCode)" }
$sourceName = if ($Variant -eq 'Local') { 'SOIL-Voice-Windows-x64-v0.1.1' } else { 'SOIL-Voice-Cloud-Windows-x64-v0.1.1' }
$exeName = if ($Variant -eq 'Local') { 'SOIL-Voice.exe' } else { 'SOIL-Voice-Cloud.exe' }
$source = Join-Path $root "outputs\$sourceName"
$files = Get-ChildItem -LiteralPath $source -File -Recurse
foreach ($file in $files) {
  $relative = $file.FullName.Substring($source.Length).TrimStart('\')
  $installed = Join-Path $target $relative
  if (-not (Test-Path -LiteralPath $installed)) { throw "Missing installed file: $relative" }
  if ((Get-FileHash -LiteralPath $file.FullName).Hash -ne (Get-FileHash -LiteralPath $installed).Hash) { throw "File differs: $relative" }
}
Write-Output "PASS $Variant installed $($files.Count) matching files"
