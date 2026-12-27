param([Parameter(Mandatory=$true)][ValidateSet('Local','Cloud')][string]$Variant)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$target = Join-Path $root "outputs\installer-test-v0.1.2-$Variant"
$exeName = if ($Variant -eq 'Local') { 'SOIL-Voice.exe' } else { 'SOIL-Voice-Cloud.exe' }
$profile = Join-Path $root "outputs\installer-test-profile-v0.1.2-$Variant"
New-Item -ItemType Directory -Path $profile -Force | Out-Null
$env:APPDATA = $profile
$env:LOCALAPPDATA = $profile
$app = Start-Process -FilePath (Join-Path $target $exeName) -PassThru
try {
  $ready = $false
  for ($i=0; $i -lt 30; $i++) {
    Start-Sleep -Milliseconds 500
    $app.Refresh()
    if ($app.HasExited) { throw "Program exited early: $($app.ExitCode)" }
    if ($app.MainWindowHandle -ne 0) { $ready = $true; break }
  }
  if (-not $ready) { throw 'Program did not display a main window' }
  Write-Output "PASS $Variant installed executable opened a window"
}
finally {
  if (-not $app.HasExited) {
    $null = $app.CloseMainWindow()
    if (-not $app.WaitForExit(5000)) { Stop-Process -Id $app.Id -Force }
  }
}
