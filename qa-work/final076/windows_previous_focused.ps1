param([Parameter(Mandatory=$true)][string]$ExpectedProjection)
$ErrorActionPreference='Stop'
$proof=(Resolve-Path result).Path
$exactRoot="$env:RUNNER_TEMP/bob-final-exact"
if (-not (Test-Path -LiteralPath $exactRoot -PathType Container)) { throw 'exact materialized source absent' }
if ((Get-Content "$proof/exact-projection.txt" -Raw | ConvertFrom-Json).projected_sha256 -cne $ExpectedProjection) { throw 'exact prior source proof absent' }
$env:PLAYWRIGHT_BROWSERS_PATH="$env:RUNNER_TEMP/bob-final-browser"
$env:BOB_DISPOSABLE_HISTORY='1'
Set-Location $exactRoot
$failed=0
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work;$exactRoot/qa-work/context-handoff075"
$out="$proof/context-handoff075";New-Item -ItemType Directory -Force "$out/host","$out/browser" | Out-Null
python -B qa-work/context-handoff075/windows075.py --http-only 2>&1 | Tee-Object "$out/host/ui.txt"
$rc=$LASTEXITCODE
if (($rc -eq 0) -and -not (Select-String -Path "$out/host/ui.txt" -SimpleMatch 'PASS actual authenticated host HTTP unfulfilled geometry ownership, 13 turns, 2 exact synthetic GET')) {$rc=1}
if ($rc -eq 0) {
  python -B qa-work/context-handoff075/windows075.py --proof-dir "$out/browser" 2>&1 | Tee-Object "$out/browser/ui.txt"
  $rc=$LASTEXITCODE
  if (($rc -eq 0) -and -not (Select-String -Path "$out/browser/ui.txt" -SimpleMatch 'PASS actual Windows Chromium UI unfulfilled geometry ownership, 13 turns, 2 exact synthetic GET')) {$rc=1}
}
"context-handoff075 final075=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work;$exactRoot/qa-work/dated-table075"
$out="$proof/dated-table075";New-Item -ItemType Directory -Force "$out/host","$out/browser" | Out-Null
python -B qa-work/dated-table075/windows075.py --http-only 2>&1 | Tee-Object "$out/host/ui.txt"
$rc=$LASTEXITCODE
if (($rc -eq 0) -and -not (Select-String -Path "$out/host/ui.txt" -SimpleMatch 'PASS actual authenticated host HTTP dated header source comparison two exact pairs, two holds, 12 synthetic GET')) {$rc=1}
if ($rc -eq 0) {
  python -B qa-work/dated-table075/windows075.py --proof-dir "$out/browser" 2>&1 | Tee-Object "$out/browser/ui.txt"
  $rc=$LASTEXITCODE
  if (($rc -eq 0) -and -not (Select-String -Path "$out/browser/ui.txt" -SimpleMatch 'PASS actual Windows Chromium UI dated header source comparison two exact pairs, two holds, 12 synthetic GET')) {$rc=1}
}
"dated-table075 final075=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work/unmet-choice075"
$out="$proof/unmet-choice075";New-Item -ItemType Directory -Force "$out/host","$out/browser" | Out-Null
python -B qa-work/unmet-choice075/actual.py | Tee-Object "$out/host/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0) { $rows=Get-Content "$out/host/ui.txt" -Raw | ConvertFrom-Json; if ($rows.Count -ne 8 -or ($rows | Where-Object { -not $_.verified })) {$rc=1} }
if ($rc -eq 0) {
  python -B qa-work/unmet-choice075/windows075.py 2>&1 | Tee-Object "$out/browser/ui.txt"
  $rc=$LASTEXITCODE
  if (($rc -eq 0) -and -not (Select-String -Path "$out/browser/ui.txt" -SimpleMatch 'PASS actual authenticated Chromium unresolved goal choice, no automatic dispatch, restart and stale owner.')) {$rc=1}
}
"unmet-choice075 final075=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work;$exactRoot/qa-work/computed_host075"
$env:ANDROID_HOME='';$env:ANDROID_SDK_ROOT=''
$out="$proof/computed-host075";New-Item -ItemType Directory -Force "$out/legacy","$out/computed" | Out-Null
python -B qa-work/computed_host075/browser_legacy075.py --native-dpapi 2>&1 | Tee-Object "$out/legacy/ui.txt"
$rc=$LASTEXITCODE
if (($rc -eq 0) -and -not (Select-String -Path "$out/legacy/ui.txt" -SimpleMatch 'PASS actual browser visual collection form, no-model fallback, selected profile, stale review hide, explicit source keep, unauthorized build refused, restart')) {$rc=1}
if ($rc -eq 0) {
  python -B qa-work/computed_host075/browser_computed075.py --native-dpapi 2>&1 | Tee-Object "$out/computed/ui.txt"
  $rc=$LASTEXITCODE
  if (($rc -eq 0) -and -not (Select-String -Path "$out/computed/ui.txt" -SimpleMatch 'PASS actual authenticated Chromium manual named tokens + calc graph field references, exact preview, stale form invalidated, opt-in review/keep/exact source download/restart, unchanged project; no inference/SDK signing')) {$rc=1}
}
"computed-host075 final075=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
$env:PYTHONPATH="$exactRoot/bob-python"
$out="$proof/mixed-context-table075";New-Item -ItemType Directory -Force $out | Out-Null
$fixtureHome="$exactRoot/final075-synthetic-home"
if (Test-Path -LiteralPath $fixtureHome) { throw 'unexpected mixed fixture home' }
New-Item -ItemType Directory $fixtureHome | Out-Null
$env:HOME=$fixtureHome;$env:USERPROFILE=$fixtureHome;$env:LOCALAPPDATA=$fixtureHome;$env:APPDATA=$fixtureHome
python -B qa-work/final075/mixed_context_table075.py 2>&1 | Tee-Object "$out/ui.txt"
$rc=$LASTEXITCODE
if (($rc -eq 0) -and -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS_ACTUAL_MIXED_TABLE_CHOICE_DOCX_CALC075')) {$rc=1}
"mixed-context-table075 final075=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
if ($failed) { exit 1 }
