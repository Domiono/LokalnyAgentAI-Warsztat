param([Parameter(Mandatory=$true)][string]$ExpectedProjection)
$ErrorActionPreference='Stop'
$proof=(Resolve-Path result).Path
$exactRoot="$env:RUNNER_TEMP/bob-final-exact"
if ((Get-Content "$proof/exact-projection.txt" -Raw | ConvertFrom-Json).projected_sha256 -cne $ExpectedProjection) { throw 'exact projection absent' }
$env:PYTHONDONTWRITEBYTECODE='1';$env:BOB_DISPOSABLE_HISTORY='1'
$env:PLAYWRIGHT_BROWSERS_PATH="$env:RUNNER_TEMP/bob-final-browser"
$native="$proof/native-runtime";New-Item -ItemType Directory -Force $native | Out-Null
# Existing 075 run used its pinned Playwright browser. The new installed-system
# browser tests retain actual machine Chrome identity and no browser substitution.
$registered=(Get-ItemProperty -LiteralPath 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\chrome.exe' -ErrorAction Stop).'(default)'
if (-not $registered -or -not [System.IO.Path]::IsPathRooted($registered)) { throw 'installed system Chrome registry path missing' }
$allowed=@($env:ProgramFiles,[Environment]::GetEnvironmentVariable('ProgramFiles(x86)'),$env:ProgramW6432) | Where-Object { $_ } | ForEach-Object { [System.IO.Path]::GetFullPath((Join-Path $_ 'Google/Chrome/Application/chrome.exe')) }
$browser=(Resolve-Path -LiteralPath $registered -ErrorAction Stop).Path
if ($browser -notin $allowed -or -not (Test-Path -LiteralPath $browser -PathType Leaf)) { throw 'installed browser outside standard machine application paths' }
$bi=Get-Item -LiteralPath $browser -Force
if (($bi.Attributes -band [IO.FileAttributes]::ReparsePoint) -or $bi.PSIsContainer) { throw 'system browser must be a regular file' }
$dir=$bi.Directory
while ($dir) { if ($dir.Attributes -band [IO.FileAttributes]::ReparsePoint) { throw 'unexpected browser path reparse point' }; $dir=$dir.Parent }
$browserSha=(Get-FileHash -LiteralPath $browser -Algorithm SHA256).Hash.ToLowerInvariant();$browserVersion=$bi.VersionInfo.ProductVersion
if ($browserSha -notmatch '^[a-f0-9]{64}$' -or $browserVersion -notmatch '^[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+$') { throw 'browser identity unavailable' }
@{distribution='installed_system_Google_Chrome'; executable_sha256=$browserSha; product_version=$browserVersion; preexisting=$true; browser_download=$false} | ConvertTo-Json -Compress | Set-Content -Encoding utf8 "$native/stage076-system-browser.txt"
function Browser-Pin { if ((Get-FileHash -Algorithm SHA256 -LiteralPath $browser).Hash.ToLowerInvariant() -cne $browserSha) { throw 'system browser changed' } }
$env:BOB_REVIEWED_SYSTEM_BROWSER076=$browser
$env:BOB_DOCX076_BROWSER_EXE=$browser;$env:BOB_DOCX076_BROWSER_SHA256=$browserSha;$env:BOB_DOCX076_BROWSER_VERSION=$browserVersion
$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD='1'
$owned="$exactRoot/final076-synthetic"
if (Get-Item -LiteralPath $owned -Force -ErrorAction SilentlyContinue) { throw 'unexpected synthetic root' }
New-Item -ItemType Directory $owned | Out-Null
$env:HOME="$owned/home";$env:USERPROFILE=$env:HOME;$env:LOCALAPPDATA="$owned/local";$env:APPDATA="$owned/appdata"
New-Item -ItemType Directory $env:HOME,$env:LOCALAPPDATA,$env:APPDATA | Out-Null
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
  python "$spatialSource/qa-work/saved-spatial-program-combined076/browser_lifecycle076.py" "$scratch/node-v24.24.0-win-x64.zip" "$scratch/engine/geometry.mjs" $browser "$scratch/qa-runtime" '55ba44e50a26c4cf6925655c58e7a887da5537992de3a0b2426a02c990d5f0ac' *> "$scratch/native-private.log"
  $rc=$LASTEXITCODE
  if ($rc -ne 0) { if (Test-Path "$scratch/result/first-failure076.json") { Copy-Item "$scratch/result/first-failure076.json" "$native/spatial076-first-failure.txt" };throw "HOLD native browser fixture exit $rc (bounded phase evidence only)" }
  $p=Get-Content -Raw "$scratch/result/native-proof076.json" | ConvertFrom-Json
  if ($p.status -cne 'PASS_ACTUAL_WINDOWS_DPAPI_MIXED_SAVED_SPATIAL_PROGRAM' -or -not $p.actual_dpapi -or $p.worker_count -ne 7 -or $p.external_requests -ne 0 -or $p.page_errors -ne 0 -or -not $p.project_unchanged -or $p.logical_erased_versions -ne 4 -or $p.logical_erased_scopes -ne 2 -or -not $p.key_envelope_absent -or -not $p.exports_unchanged -or -not $p.other_store_unchanged -or -not $p.no_physical_wipe_claim -or -not $p.program_archive_unchanged -or -not $p.program_dpapi_key_unchanged -or -not $p.program_stale_commit_held -or -not $p.program_erase_peer_clarified -or -not $p.program_after_erase_new_review -or -not $p.program_no_execution -or $p.program_archive_bytes -le 0) { throw 'exact native proof absent' }
  $reaped=Get-Content -Raw "$scratch/qa-runtime/native-reaped.json" | ConvertFrom-Json
  if (-not $reaped.browser_closed -or -not $reaped.all_reaped -or ($reaped.children | Where-Object {-not $_.reaped})) { throw 'spatial owned children not reaped' }
  Copy-Item "$scratch/result/native-proof076.json" "$native/spatial076-native-proof.txt"
  Copy-Item "$scratch/qa-runtime/native-reaped.json" "$native/spatial076-native-reaped.txt"
  'saved-spatial-program076 windows=0' | Tee-Object -Append "$proof/status.txt"
} finally { $env:TMP=$oldTmp;$env:TEMP=$oldTemp;Set-Location $exactRoot }
# Stages3 and5: previous exact authenticated HTTP + system Chromium fixtures.
foreach ($group in @('research-combined076','table-identity076')) {
 $out="$proof/$group";New-Item -ItemType Directory -Force "$out/host","$out/browser" | Out-Null
 $env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work/$group"
 python -B "qa-work/$group/windows076.py" --http-only --proof-dir "$out/host" | Tee-Object "$out/host/ui.txt"
 if ($LASTEXITCODE) { exit $LASTEXITCODE }
 Browser-Pin
 python -B "qa-work/$group/windows076.py" --proof-dir "$out/browser" | Tee-Object "$out/browser/ui.txt"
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
# Full suite already reran all three legacy research modules, retain separate
# exact previously accepted focused assertions and their actual summaries too.
foreach ($case in @('test_research_checks059.py','test_research_audit059.py','test_research_stop059.py')) {
 $env:PYTHONPATH="$exactRoot/bob-python"
 python -m unittest discover -s bob-python/tests -p $case 2>&1 | Tee-Object "$native/legacy-$case.txt"
 if ($LASTEXITCODE) { exit $LASTEXITCODE }
}
# Stage4: exact previously passing Chrome filechooser fixture, separate
# synthetic root; same eight stages and native/persisted evidence assertions.
$out="$proof/docx076";New-Item -ItemType Directory -Force "$out/browser" | Out-Null
$fixtureRoot="$owned/docx-fixtures";New-Item -ItemType Directory $fixtureRoot | Out-Null
$env:BOB_DOCX076_FIXTURE_ROOT=$fixtureRoot
$docxUnusedBrowser="$owned/docx-unused-browser-cache"
if (Get-Item -LiteralPath $docxUnusedBrowser -Force -ErrorAction SilentlyContinue) { throw 'unexpected browser cache acquisition' }
$priorBrowserPath=$env:PLAYWRIGHT_BROWSERS_PATH
$env:PLAYWRIGHT_BROWSERS_PATH=$docxUnusedBrowser
python -c "import importlib.metadata as m,playwright,pathlib,hashlib,json; p=pathlib.Path(playwright.__file__).resolve().parent; assert m.version('playwright')=='1.62.0'; paths=['__init__.py','driver/node.exe','driver/package/cli.js']; assert all((p/x).is_file() for x in paths); print(json.dumps({'version':m.version('playwright'),'installed_files_sha256':{x:hashlib.sha256((p/x).read_bytes()).hexdigest() for x in paths}},sort_keys=True))" | Tee-Object "$native/docx076-playwright.txt"
if ($LASTEXITCODE) { exit $LASTEXITCODE }

$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work;$exactRoot/qa-work/docx-picker076"
Browser-Pin
python -B qa-work/docx-picker076/browser076.py --native-dpapi | Tee-Object "$out/browser/ui.txt"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
Browser-Pin
if (-not (Select-String -Path "$out/browser/ui.txt" -SimpleMatch 'PASS actual installed Windows Chromium DOCX file chooser, exact bounded local bytes, historical receipt and owner isolation; no inference or persistence.')) { throw 'actual browser proof absent' }
$stages=@(Get-Content "$out/browser/ui.txt" | Where-Object { $_.StartsWith('QA_DOCX_STAGE ') } | ForEach-Object { $_.Substring(14) })
$expectedStages=@('chooser_cancel_discard_no_bytes','large_attachment_questions','same_name_reselect_external_hold','native_ntfs_path','peer_ordinary_stale_held','native_dpapi_peer_held','reset_visible_and_stale','restart_exact')
if (($stages -join '|') -cne ($expectedStages -join '|')) { throw 'actual progressive checkpoint proof absent' }
$browserProof=(Get-Content "$out/browser/ui.txt" | Where-Object { $_.StartsWith('{') } | Select-Object -Last 1) | ConvertFrom-Json
if (-not $browserProof.fixture_temp_absent -or -not $browserProof.owned_child_reaped -or -not $browserProof.native_dpapi_peer -or -not $browserProof.actual_filechooser_event -or $browserProof.physical_os_dialog_human -or $browserProof.model_calls -ne 0 -or $browserProof.external_page_requests -ne 0 -or $browserProof.page_errors -ne 0 -or -not $browserProof.no_docx_persistence -or $browserProof.binary_transfers.Count -ne 8 -or -not $browserProof.stale_peer_reset_restart_held) { throw 'actual browser cleanup and receipt proof absent' }
if (Get-ChildItem -LiteralPath $fixtureRoot -Force | Select-Object -First 1) { throw 'HOLD browser fixture root not empty after exact cleanup' }
if (Get-Item -LiteralPath $docxUnusedBrowser -Force -ErrorAction SilentlyContinue) { throw 'unexpected browser acquisition/cache created' }
$env:PLAYWRIGHT_BROWSERS_PATH=$priorBrowserPath

'docx076 windows=0' | Tee-Object -Append "$proof/status.txt"
# Stage6: exact constructor fixture and previous actual Chromium assertions.
$out="$proof/constructor076";New-Item -ItemType Directory -Force $out | Out-Null
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work/constructor076"
python -B qa-work/constructor076/test_selected076.py 2>&1 | Tee-Object "$out/regression.log"
if ($LASTEXITCODE -or -not (Select-String -Path "$out/regression.log" -SimpleMatch 'PASS locked 10/10: four exact initial findings, one fresh after stale, clean/dynamic/owner holds, no network/model/write; platform=nt')) { throw 'constructor locked case proof absent' }
'constructor-locked=0' | Tee-Object -Append "$proof/status.txt"
python -B qa-work/constructor076/browser_selected076.py 2>&1 | Tee-Object "$out/ui.txt"
if ($LASTEXITCODE -or -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS actual authenticated Chromium selected-project positive/clean visible response, exact source unchanged; platform=nt') -or -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS actual authenticated HTTP streamed response, tokenless held and exact bytes unchanged')) { throw 'constructor actual browser proof absent' }
'constructor-browser=0' | Tee-Object -Append "$proof/status.txt"
Browser-Pin
Set-Location $env:GITHUB_WORKSPACE
git diff --exit-code HEAD -- bob-android bob-python creative
if ($LASTEXITCODE) { exit $LASTEXITCODE }
