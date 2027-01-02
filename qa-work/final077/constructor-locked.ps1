param([Parameter(Mandatory=$true)][string]$ExpectedProjection)
$ErrorActionPreference='Stop'
$proof=(Resolve-Path result).Path
$exactRoot="$env:RUNNER_TEMP/bob-final-exact"
if ((Get-Content "$proof/exact-projection.txt" -Raw | ConvertFrom-Json).projected_sha256 -cne $ExpectedProjection) { throw 'exact projection absent' }
$env:PYTHONDONTWRITEBYTECODE='1';$env:BOB_DISPOSABLE_HISTORY='1'
$env:PLAYWRIGHT_BROWSERS_PATH="$env:RUNNER_TEMP/bob-final-browser"
$native="$proof/native-runtime";New-Item -ItemType Directory -Force $native | Out-Null
$env:PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD='1'
$owned="$exactRoot/final076-synthetic"
if (Get-Item -LiteralPath $owned -Force -ErrorAction SilentlyContinue) { throw 'unexpected synthetic root' }
New-Item -ItemType Directory $owned | Out-Null
$env:HOME="$owned/home";$env:USERPROFILE=$env:HOME;$env:LOCALAPPDATA="$owned/local";$env:APPDATA="$owned/appdata"
New-Item -ItemType Directory $env:HOME,$env:LOCALAPPDATA,$env:APPDATA | Out-Null
Set-Location $exactRoot
# Stage6: exact constructor fixture and previous actual Chromium assertions.
$out="$proof/constructor076";New-Item -ItemType Directory -Force $out | Out-Null
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work/constructor076"
python -B "$env:GITHUB_WORKSPACE/result/bounded-fixture076.py" qa-work/constructor076/test_selected076.py 2>&1 | Tee-Object "$out/regression.log"
if ($LASTEXITCODE -or -not (Select-String -Path "$out/regression.log" -SimpleMatch 'PASS locked 10/10: four exact initial findings, one fresh after stale, clean/dynamic/owner holds, no network/model/write; platform=nt')) { throw 'constructor locked case proof absent' }
'constructor-locked=0' | Tee-Object -Append "$proof/status.txt"
Set-Location $env:GITHUB_WORKSPACE
git diff --exit-code HEAD -- bob-android bob-python creative
if ($LASTEXITCODE) { exit $LASTEXITCODE }
