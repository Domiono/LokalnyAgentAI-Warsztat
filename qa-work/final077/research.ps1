param([Parameter(Mandatory=$true)][string]$ExpectedProjection)
$ErrorActionPreference='Stop'
$proof=(Resolve-Path result).Path
$exactRoot="$env:RUNNER_TEMP/bob-final-exact"
if ((Get-Content "$proof/exact-projection.txt" -Raw | ConvertFrom-Json).projected_sha256 -cne $ExpectedProjection) { throw 'exact projection absent' }
$env:PYTHONDONTWRITEBYTECODE='1';$env:BOB_DISPOSABLE_HISTORY='1'
$env:PLAYWRIGHT_BROWSERS_PATH="$env:RUNNER_TEMP/bob-final-browser"
$native="$proof/native-runtime";New-Item -ItemType Directory -Force $native | Out-Null
# Exact previously successful installed Edge; no fallback, download, or policy change.
$allowed=@("${env:ProgramFiles(x86)}/Microsoft/Edge/Application/msedge.exe","$env:ProgramFiles/Microsoft/Edge/Application/msedge.exe")
$browser=$allowed | Where-Object { Test-Path -LiteralPath $_ -PathType Leaf } | Select-Object -First 1
if (-not $browser) { throw 'HOLD prior installed Edge not present' }
$browser=(Resolve-Path -LiteralPath $browser).Path
$bi=Get-Item -LiteralPath $browser -Force
if (($bi.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $bi.PSIsContainer) { throw 'system browser must be a regular file' }
$dir=$bi.Directory
while ($dir) { if ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'unexpected browser path reparse point' }; $dir=$dir.Parent }
$browserSha=(Get-FileHash -LiteralPath $browser -Algorithm SHA256).Hash.ToLowerInvariant();$browserVersion=$bi.VersionInfo.ProductVersion
if ($browserSha -cne '16a60fd58dc3af1437acd28130f0b14e5bdeffb270ab2bebf2be5b40cdf7ff43' -or $browserVersion -cne '159.0.4402.55') { throw 'HOLD installed Edge differs from prior passing identity' }
@{distribution='installed_system_Microsoft_Edge'; executable_sha256=$browserSha; product_version=$browserVersion; preexisting=$true; browser_download=$false} | ConvertTo-Json -Compress | Set-Content -Encoding utf8 "$native/stage076-system-browser.txt"
function Browser-Pin { if ((Get-FileHash -Algorithm SHA256 -LiteralPath $browser).Hash.ToLowerInvariant() -cne $browserSha) { throw 'system browser changed' } }
$env:BOB_REVIEWED_SYSTEM_BROWSER076=$browser
$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD='1'
$owned="$exactRoot/final076-synthetic"
if (Get-Item -LiteralPath $owned -Force -ErrorAction SilentlyContinue) { throw 'unexpected synthetic root' }
New-Item -ItemType Directory $owned | Out-Null
$env:TMP="$owned/browser-temp";$env:TEMP=$env:TMP;$env:TMPDIR=$env:TMP
New-Item -ItemType Directory $env:TMP | Out-Null
Set-Location $exactRoot
# Stages3 and5: previous exact authenticated HTTP + system Chromium fixtures.
foreach ($group in @('research-combined076')) {
 $out="$proof/$group";New-Item -ItemType Directory -Force "$out/host","$out/browser" | Out-Null
 $env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work/$group"
 python -B "$env:GITHUB_WORKSPACE/result/bounded-fixture076.py" "qa-work/$group/windows076.py" --http-only --proof-dir "$out/host" | Tee-Object "$out/host/ui.txt"
 if ($LASTEXITCODE) { exit $LASTEXITCODE }
 Browser-Pin
 python -B "$env:GITHUB_WORKSPACE/result/bounded-fixture076.py" "qa-work/$group/windows076.py" --proof-dir "$out/browser" | Tee-Object "$out/browser/ui.txt"
 if ($LASTEXITCODE) { exit $LASTEXITCODE }
 if ($group -eq 'research-combined076') {
  if (-not (Select-String -Path "$out/browser/ui.txt" -SimpleMatch 'PASS actual Windows Chromium UI combined research exact refresh, rollback, scalar comparison and abstention, local zero; owner reset.')) { throw 'actual browser proof absent' }
  foreach ($kind in @('host','chromium')) { foreach ($case in @('triad','subset','rollback','equal','qualified','grouping')) { foreach ($part in @('anchor','after','result','pair','initial')) { $file="$group-$kind-$case-$part.txt";if (-not (Test-Path -LiteralPath "$out/native-runtime/$file" -PathType Leaf)) { throw 'missing bounded case proof' };Copy-Item "$out/native-runtime/$file" "$native/$file" } } }
 } else {
  if (-not (Select-String -Path "$out/browser/ui.txt" -SimpleMatch 'PASS actual Windows Chromium UI table identity comparison two exact pairs, two holds, 12 synthetic GET and local zero; owner reset.')) { throw 'actual browser proof absent' }
  foreach ($kind in @('host','chromium')) { foreach ($case in @('differing-lot','invalid-duplicate','duplicate-count','date-separate')) { $file="$group-$kind-$case.txt";if (-not (Test-Path -LiteralPath "$out/native-runtime/$file" -PathType Leaf)) { throw 'missing bounded case proof' };Copy-Item "$out/native-runtime/$file" "$native/$file" } }
 }
 "$group host=0 chromium=0" | Tee-Object -Append "$proof/status.txt"
}
Browser-Pin
Set-Location $env:GITHUB_WORKSPACE
git diff --exit-code HEAD -- bob-android bob-python creative
if ($LASTEXITCODE) { exit $LASTEXITCODE }
