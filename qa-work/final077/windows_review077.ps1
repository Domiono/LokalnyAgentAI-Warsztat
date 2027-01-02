param([Parameter(Mandatory=$true)][string]$ExpectedProjection,[Parameter(Mandatory=$true)][string]$BaselineExact)
$ErrorActionPreference='Stop'
$proof=(Resolve-Path result).Path
$exactRoot="$env:RUNNER_TEMP/bob-final-exact"
if ((Get-Content "$proof/exact-projection.txt" -Raw | ConvertFrom-Json).projected_sha256 -cne $ExpectedProjection) { throw 'exact projection absent' }
$runner=(Resolve-Path -LiteralPath $env:RUNNER_TEMP).Path
$baseline=(Resolve-Path -LiteralPath $BaselineExact).Path
if ($runner -eq [IO.Path]::GetPathRoot($runner) -or $baseline -ne (Join-Path $runner 'bob-final-baseline076')) { throw 'baseline exact owned path required' }
if (Test-Path Env:BOB_METHOD_QA_LINUX) { throw 'native DPAPI only' }
$owned=Join-Path $runner ("bob-review-live-compat077-"+$env:GITHUB_RUN_ID)
if (Test-Path -LiteralPath $owned) { throw 'review scratch not fresh' }
New-Item -ItemType Directory -Path $owned | Out-Null
$env:BOB_REVIEW_SCRATCH=$owned
$env:BOB_REVIEW_BASE=$baseline
$env:BOB_NATIVE_REVIEW077='1'
$env:BOB_DISPOSABLE_HISTORY='1'
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work"
$env:PLAYWRIGHT_BROWSERS_PATH="$runner/bob-final-browser"
$env:PYTHONDONTWRITEBYTECODE='1'
$out="$proof/review077";New-Item -ItemType Directory -Force $out | Out-Null
try {
 Set-Location $exactRoot
 python -B qa-work/review-restart077/windows_review_restart077.py 2>&1 | Tee-Object "$out/ui.txt"
 $rc=$LASTEXITCODE
 if ($rc -or -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS native live same-inode changed bytes freshly captured, 3 current records and changed criterion; equal-byte replaced inode held zero reads') -or -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS foreign owner, real expiry, exact released downgrade/discard/new reader with same DPAPI envelope and no duplicate history')) { throw 'native corrected review proof absent' }
 'review-browser077=0' | Tee-Object -Append "$proof/status.txt"
 python -B qa-work/test_native_methods_http070.py 2>&1 | Tee-Object "$out/method-http.txt"
 $rc=$LASTEXITCODE
 if ($rc -or -not (Select-String -Path "$out/method-http.txt" -SimpleMatch 'PASS real Windows DPAPI actual authenticated HTTP/State private bank consent/stale/restart/fresh advisory/revoke/lost key/erase; source and pilot intact')) { throw 'native method proof absent' }
 'method-http077=0' | Tee-Object -Append "$proof/status.txt"
 $native="$proof/native-runtime";New-Item -ItemType Directory -Force $native | Out-Null
 Copy-Item -LiteralPath "$out/method-http.txt" "$native/review077-method-http.txt"

} finally {
 Set-Location $env:GITHUB_WORKSPACE
 if (([IO.Path]::GetFullPath($owned)) -cne ([IO.Path]::GetFullPath((Join-Path $runner ("bob-review-live-compat077-"+$env:GITHUB_RUN_ID))))) { throw 'unexpected owned root' }
 $item=Get-Item -LiteralPath $owned -Force -ErrorAction SilentlyContinue
 if ($item) {
  if (($item.Attributes -band [IO.FileAttributes]::ReparsePoint) -or (Get-ChildItem -LiteralPath $owned -Recurse -Force -Attributes ReparsePoint | Select-Object -First 1)) { throw 'unexpected reparse point' }
  Remove-Item -LiteralPath $owned -Recurse -Force -ErrorAction Stop
 }
 if (Test-Path -LiteralPath $owned) { throw 'owned review root remains' }
 'PASS exact owned review scratch absent' | Set-Content -Encoding utf8 "$out/cleanup.txt"
}
