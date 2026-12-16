# Usage: ./check.ps1 "name of the finished download" ["publisher SHA-256"]
param([Parameter(Mandatory)][string]$Name, [string]$Sha256)
$ErrorActionPreference = 'Stop'
Set-Location -LiteralPath $PSScriptRoot
New-Item -ItemType Directory -Force cleared | Out-Null
docker compose --profile check run --rm signatures
if ($LASTEXITCODE -ne 0) { throw 'Signature update failed. Nothing was released.' }
$checkArgs = @($Name); if ($Sha256) { $checkArgs += $Sha256 }
docker compose --profile check run --rm check @checkArgs
if ($LASTEXITCODE -ne 0) { throw 'Not released.' }
# Put back the Windows "downloaded from the internet" mark, then prove it is there.
$target = Join-Path $PSScriptRoot "cleared/$Name"
$files = @(Get-Item -LiteralPath $target) + @(Get-ChildItem -LiteralPath $target -Recurse -File -Force -ErrorAction SilentlyContinue) | Where-Object { -not $_.PSIsContainer }
foreach ($f in $files) {
  Set-Content -LiteralPath $f.FullName -Stream Zone.Identifier -Value "[ZoneTransfer]`r`nZoneId=3"
  if (-not (Get-Content -LiteralPath $f.FullName -Stream Zone.Identifier)) { throw "Could not mark $($f.FullName)" }
}
Write-Host "Done. $($files.Count) file(s) in the cleared folder, marked as downloaded."
