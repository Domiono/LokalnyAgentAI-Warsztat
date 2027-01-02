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
# Stage1+2: exact previous mixed saved spatial/program fixture with fresh exact
# current source, not a replay of its historic product patches.
$scratch="$owned/saved-spatial-program-combined076";$spatialSource="$scratch/exact";$qa="$spatialSource/qa-work/geometry070"
New-Item -ItemType Directory $scratch | Out-Null
Set-Location $env:GITHUB_WORKSPACE
python -c "import subprocess; exec(compile(subprocess.check_output(['git','cat-file','blob','HEAD:qa-work/geometry070/materialize_git_tree070.py']),'exact-git-source','exec'))" "$PWD" $spatialSource $env:GITHUB_SHA | Tee-Object "$native/spatial076-exact-source.txt"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$env:PYTHONPATH="$spatialSource/bob-python;$spatialSource/qa-work"
$archive="$scratch/manifold-3d-4.0.0.tgz";$nodeZip="$scratch/node-v24.24.0-win-x64.zip"
curl.exe --fail --location --proto '=https' --max-time 60 --max-filesize 289090 'https://registry.npmjs.org/manifold-3d/-/manifold-3d-4.0.0.tgz' -o $archive
if ($LASTEXITCODE) { exit $LASTEXITCODE }
python "$qa/provision_geometry_ci070.py" desktop "$qa/reference" $archive "$scratch/engine" $spatialSource | Tee-Object "$proof/spatial076-geometry-assets.log"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
curl.exe --fail --location --proto '=https' --max-time 120 --max-filesize 37858374 'https://nodejs.org/dist/v24.24.0/node-v24.24.0-win-x64.zip' -o $nodeZip
if ($LASTEXITCODE) { exit $LASTEXITCODE }
python "$qa/test_node_pin070.py" $nodeZip | Tee-Object "$native/spatial076-node-distribution.txt"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
if (-not (Select-String -Path "$native/spatial076-node-distribution.txt" -Pattern '^PASS actual exact official ZIP/exe/full distributed LICENSE provision')) { throw 'missing official distribution proof' }
Browser-Pin
New-Item -ItemType Directory "$scratch/qa-runtime","$scratch/temp" | Out-Null
$oldTmp=$env:TMP;$oldTemp=$env:TEMP;$env:TMP="$scratch/temp";$env:TEMP="$scratch/temp"
Set-Location $scratch
try {
  python "$env:GITHUB_WORKSPACE/result/spatial-diagnostic076.py" "$spatialSource/qa-work/saved-spatial-program-combined076/browser_lifecycle076.py" "$scratch/node-v24.24.0-win-x64.zip" "$scratch/engine/geometry.mjs" $browser "$scratch/qa-runtime" '55ba44e50a26c4cf6925655c58e7a887da5537992de3a0b2426a02c990d5f0ac' *> "$scratch/native-private.log"
  $rc=$LASTEXITCODE
  if ($rc -ne 0) { if (Test-Path "$scratch/result/first-failure076.json") { Copy-Item "$scratch/result/first-failure076.json" "$native/spatial076-first-failure.txt" };if (Test-Path "$scratch/result/early-failure076.json") { Copy-Item "$scratch/result/early-failure076.json" "$native/spatial076-early-failure.txt" };throw "HOLD native browser fixture exit $rc (bounded phase evidence only)" }
  $p=Get-Content -Raw "$scratch/result/native-proof076.json" | ConvertFrom-Json
  if ($p.status -cne 'PASS_ACTUAL_WINDOWS_DPAPI_MIXED_SAVED_SPATIAL_PROGRAM' -or -not $p.actual_dpapi -or $p.worker_count -ne 7 -or $p.external_requests -ne 0 -or $p.page_errors -ne 0 -or -not $p.project_unchanged -or $p.logical_erased_versions -ne 4 -or $p.logical_erased_scopes -ne 2 -or -not $p.key_envelope_absent -or -not $p.exports_unchanged -or -not $p.other_store_unchanged -or -not $p.no_physical_wipe_claim -or -not $p.program_archive_unchanged -or -not $p.program_dpapi_key_unchanged -or -not $p.program_stale_commit_held -or -not $p.program_erase_peer_clarified -or -not $p.program_after_erase_new_review -or -not $p.program_no_execution -or $p.program_archive_bytes -le 0) { throw 'exact native proof absent' }
  $reaped=Get-Content -Raw "$scratch/qa-runtime/native-reaped.json" | ConvertFrom-Json
  if (-not $reaped.browser_closed -or -not $reaped.all_reaped -or ($reaped.children | Where-Object {-not $_.reaped})) { throw 'spatial owned children not reaped' }
  Copy-Item "$scratch/result/native-proof076.json" "$native/spatial076-native-proof.txt"
  Copy-Item "$scratch/qa-runtime/native-reaped.json" "$native/spatial076-native-reaped.txt"
  'saved-spatial-program076 windows=0' | Tee-Object -Append "$proof/status.txt"
} finally { $env:TMP=$oldTmp;$env:TEMP=$oldTemp;Set-Location $exactRoot }
$env:PYTHONPATH="$spatialSource/bob-python"
$typedProof="$native/lateral077-typed-proof.txt"
python -B "$spatialSource/qa-work/lateral_spatial077/windows_typed077.py" $nodeZip "$scratch/engine/geometry.mjs" "$scratch/lateral077-typed" $typedProof | Tee-Object "$native/lateral077-typed-ui.txt"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
if (-not (Select-String -Path "$native/lateral077-typed-ui.txt" -SimpleMatch 'PASS_WINDOWS_TYPED_LATERAL077')) { throw 'integrated actual typed geometry proof absent' }
$p=Get-Content -Raw -LiteralPath $typedProof | ConvertFrom-Json
if ($p.status -cne 'PASS_ACTUAL_WINDOWS_TYPED_LATERAL077') { throw 'integrated typed geometry receipt absent' }
'lateral-typed077 windows=0' | Tee-Object -Append "$proof/status.txt"
Browser-Pin
Set-Location $env:GITHUB_WORKSPACE
git diff --exit-code HEAD -- bob-android bob-python creative
if ($LASTEXITCODE) { exit $LASTEXITCODE }
