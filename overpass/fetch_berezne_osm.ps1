param(
  [string]$QueryPath = "overpass\berezne_roads_tracks.overpassql",
  [string]$OutputPath = "data\osm_berezne_roads_tracks.overpass.json",
  [string]$Endpoint = "https://overpass-api.de/api/interpreter"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $QueryPath)) {
  throw "Query file not found: $QueryPath"
}

$outputDir = Split-Path -Parent $OutputPath
if ($outputDir -and -not (Test-Path -LiteralPath $outputDir)) {
  New-Item -ItemType Directory -Path $outputDir | Out-Null
}

$query = Get-Content -Raw -LiteralPath $QueryPath
$body = @{ data = $query }

Invoke-WebRequest `
  -Uri $Endpoint `
  -Method Post `
  -Body $body `
  -ContentType "application/x-www-form-urlencoded; charset=UTF-8" `
  -OutFile $OutputPath

Write-Host "Saved Overpass JSON to $OutputPath"

