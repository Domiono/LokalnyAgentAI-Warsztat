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
$env:TMP="$owned/browser-temp";$env:TEMP=$env:TMP;$env:TMPDIR=$env:TMP
New-Item -ItemType Directory $env:TMP | Out-Null
Set-Location $exactRoot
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
python -B "$env:GITHUB_WORKSPACE/result/bounded-fixture076.py" qa-work/docx-picker076/browser076.py --native-dpapi | Tee-Object "$out/browser/ui.txt"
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
Browser-Pin
Set-Location $env:GITHUB_WORKSPACE
git diff --exit-code HEAD -- bob-android bob-python creative
if ($LASTEXITCODE) { exit $LASTEXITCODE }
