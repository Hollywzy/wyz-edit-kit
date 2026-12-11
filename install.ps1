# wyz-edit-kit installer for Windows (PowerShell).
#   install.ps1                install everything
#   install.ps1 -NoRemotion    skip the Remotion skills (downloaded from Remotion's own repo)
# Skills with the same name are backed up first to %USERPROFILE%\.claude\skills-backup\<date>; nothing is lost.
# Your brand kits and any sounds you added to the SFX library are never overwritten.
param([switch]$NoRemotion)
$ErrorActionPreference = "Stop"
$claude = Join-Path $env:USERPROFILE ".claude"
$dst = Join-Path $claude "skills"
$bk = Join-Path $claude ("skills-backup\" + (Get-Date -Format "yyyyMMdd-HHmmss"))
$kit = Join-Path $claude "motion-kit"

Write-Host "== Skills"
New-Item -ItemType Directory -Force -Path $dst | Out-Null
Get-ChildItem (Join-Path $PSScriptRoot "skills") -Directory | ForEach-Object {
  $target = Join-Path $dst $_.Name
  if (Test-Path $target) { New-Item -ItemType Directory -Force -Path $bk | Out-Null; Move-Item $target (Join-Path $bk $_.Name) }
  Copy-Item $_.FullName $target -Recurse
  Write-Host "  installed /$($_.Name)"
}
if (Test-Path $bk) { Write-Host "  (your previous versions were saved in $bk)" }

Write-Host "== Brand kits"
$brands = Join-Path $kit "brands"
New-Item -ItemType Directory -Force -Path $brands | Out-Null
if (-not (Test-Path (Join-Path $brands "README.md"))) { Copy-Item (Join-Path $PSScriptRoot "motion-kit\brands\README.md") $brands }
if (-not (Test-Path (Join-Path $brands "_template"))) { Copy-Item (Join-Path $PSScriptRoot "motion-kit\brands\_template") $brands -Recurse }

Write-Host "== SFX library"
$src = Join-Path $PSScriptRoot "motion-kit\sfx"
$sfx = Join-Path $kit "sfx"
foreach ($sub in "sfx_openverse\hits", "sfx_openverse\raw", "scripts") { New-Item -ItemType Directory -Force -Path (Join-Path $sfx $sub) | Out-Null }
foreach ($sub in "sfx_openverse\hits", "sfx_openverse\raw") {
  Get-ChildItem (Join-Path $src $sub) -File | ForEach-Object {
    $t = Join-Path (Join-Path $sfx $sub) $_.Name
    if (-not (Test-Path $t)) { Copy-Item $_.FullName $t }
  }
}
Copy-Item (Join-Path $src "scripts\sfx_tools.py") (Join-Path $sfx "scripts") -Force
Copy-Item (Join-Path $src "README.md") $sfx -Force
$myLic = Join-Path $sfx "sfx_openverse\licenses.json"
$newLic = Get-Content (Join-Path $src "sfx_openverse\licenses.json") -Raw -Encoding UTF8 | ConvertFrom-Json
if (Test-Path $myLic) {
  $mine = @(Get-Content $myLic -Raw -Encoding UTF8 | ConvertFrom-Json)
  $have = $mine | ForEach-Object { $_.name }
  $merged = $mine + @($newLic | Where-Object { $have -notcontains $_.name })
  $merged | ConvertTo-Json -Depth 5 | Set-Content $myLic -Encoding UTF8
} else { Copy-Item (Join-Path $src "sfx_openverse\licenses.json") $myLic }

if (-not $NoRemotion) {
  Write-Host "== Remotion skills (from github.com/remotion-dev/skills)"
  if (Get-Command npx -ErrorAction SilentlyContinue) {
    npx --yes skills add remotion-dev/skills -g -a claude-code -y *> $null
    if ($LASTEXITCODE -eq 0) { Write-Host "  installed the Remotion skills" }
    else { Write-Host "  could not install them now; later run:  npx skills add remotion-dev/skills -g -a claude-code" }
  } else { Write-Host "  skipped: needs Node.js. After installing Node, run:  npx skills add remotion-dev/skills -g -a claude-code" }
}

Write-Host ""
Write-Host "== Checking your computer"
if (-not (Get-Command node -ErrorAction SilentlyContinue)) { Write-Host "  Missing: Node.js 22+  ->  nodejs.org (LTS)" }
if (-not (Get-Command ffmpeg -ErrorAction SilentlyContinue)) { Write-Host "  Missing: FFmpeg  ->  winget install ffmpeg" }
if (-not (Get-Command python -ErrorAction SilentlyContinue)) { Write-Host "  Missing: Python 3  ->  python.org (tick 'Add python.exe to PATH'), then:  python -m pip install pillow numpy" }
if (-not (Get-Command yt-dlp -ErrorAction SilentlyContinue)) { Write-Host "  For /clip with links or live streams:  winget install yt-dlp.yt-dlp" }
Write-Host "  For /clip:  python -m pip install faster-whisper"
Write-Host ""
Write-Host "Done. Close and reopen Claude Code, then type:  /wyz"
