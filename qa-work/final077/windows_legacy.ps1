param([Parameter(Mandatory=$true)][string]$ExpectedParent,[Parameter(Mandatory=$true)][string]$ExpectedTree,[Parameter(Mandatory=$true)][string]$ExpectedProjection,[Parameter(Mandatory=$true)][string]$ExpectedCount,[Parameter(Mandatory=$true)][string]$SourceDelta)
New-Item -ItemType Directory -Force result | Out-Null
$proof=(Resolve-Path result).Path
$parent=$ExpectedParent
if ($parent -notmatch '^[a-f0-9]{40}$' -or (git rev-parse 'HEAD^').Trim() -ne $parent) { throw 'reviewed parent mismatch' }
if ((git diff --name-status HEAD^ HEAD -- qa-work/pracus-windows078-probe.txt).Trim() -ne "A`tqa-work/pracus-windows078-probe.txt") { throw 'release marker must be newly added' }
if ((git rev-parse "$parent^{tree}").Trim() -ne $ExpectedTree) { throw 'reviewed parent tree mismatch' }
git rev-parse 'HEAD^' | Tee-Object "$proof/source-parent.txt"
git rev-parse HEAD | Tee-Object result/source.txt
$baseline='8781b99921403f4fffbe1442b7ab144912d8b6ad'
if ((git remote get-url origin).Trim() -cne 'https://github.com/Domiono/LokalnyAgentAI-Warsztat') { throw 'unexpected public origin' }
git fetch --no-tags --depth=1 origin $baseline
if ($LASTEXITCODE) { exit $LASTEXITCODE }
if ((git rev-parse "$baseline^{tree}").Trim() -cne 'c3aaa2f881ea5a200e7084a54f745b04f6bc9c65') { throw 'exact old aspect tree mismatch' }
if ((git rev-parse HEAD) -ne $env:GITHUB_SHA) { throw 'source mismatch' }
$runner=(Resolve-Path -LiteralPath $env:RUNNER_TEMP).Path
if ($runner -eq [System.IO.Path]::GetPathRoot($runner)) { throw 'unsafe runner temp' }
$ownedNames=@('bob-final-exact','bob-final-browser','bob-final-071-focus','bob-final073-host','bob-final073-scope-http','bob-final073-scope-ui','bob-final073-pin-http','bob-final073-memory-browser-http','bob-final073-pin-memory-ui','bob-final073-own-name-ui','bob-final073-context072')
foreach ($n in $ownedNames) { if (Get-Item -LiteralPath (Join-Path $runner $n) -Force -ErrorAction SilentlyContinue) { throw 'reviewed scratch already exists' } }
New-Item -ItemType Directory -Force "$proof/cleanup" | Out-Null
'final074-reviewed-scratch-owned' | Set-Content -Encoding utf8 "$proof/cleanup/owned-scratch.txt"
$exactRoot="$env:RUNNER_TEMP/bob-final-exact"
python -c "import subprocess; exec(compile(subprocess.check_output(['git','cat-file','blob','HEAD:qa-work/geometry070/materialize_git_tree070.py']),'exact-git-source','exec'))" "$PWD" $exactRoot $env:GITHUB_SHA | Tee-Object "$proof/exact-current-source.txt"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
@'
import hashlib,json,pathlib,re,subprocess,sys
repo,source,expected_delta,expected_projection,expected_count,projection_path,expected_source_delta= sys.argv[1:]
def git(*a):return subprocess.check_output(['git','-C',repo,*a],timeout=90)
def sha(b):return hashlib.sha256(b).hexdigest()
def need(x,msg):
 if not x:raise RuntimeError(msg)
need(re.fullmatch('[a-f0-9]{64}',expected_delta) and re.fullmatch('[a-f0-9]{64}',expected_projection) and expected_count.isascii() and expected_count.isdecimal(),'unresolved exact release pins')
raw_delta=git('diff','--no-renames','--name-status','-z','HEAD^','HEAD')
need(sha(raw_delta)==expected_delta,'reviewed exact delta status/path list mismatch')
parts=raw_delta.split(b'\0')
need(parts[-1]==b'' and len(parts)>1 and len(parts)%2==1,'malformed exact activation delta')
statuses={parts[i+1].decode('utf-8','strict'):parts[i].decode('ascii','strict') for i in range(0,len(parts)-1,2)}
need(len(statuses)==(len(parts)-1)//2 and set(statuses.values())=={'A'},'final activation must contain only exact new paths')
need(set(statuses)=={'.github/workflows/bob-final-windows-078.yml','qa-work/pracus-windows078-probe.txt'},'exact two QA activation paths required')
changed=set(statuses)
base=pathlib.Path(source).resolve(strict=True)
hashes={}
for row in git('ls-tree','-r','-z','HEAD').split(b'\0'):
 if not row:continue
 info,name=row.split(b'\t',1);mode,kind,oid=info.decode('ascii').split();name=name.decode('utf-8','strict');p=pathlib.PurePosixPath(name)
 need(mode in ('100644','100755') and kind=='blob' and p.as_posix()==name and not p.is_absolute() and all(x not in ('','.','..') and ':' not in x and '\\' not in x for x in p.parts),'unsafe source path')
 f=base.joinpath(*p.parts);need(f.is_file() and not f.is_symlink() and name not in hashes,'exact regular source file required')
 b=f.read_bytes();need(hashlib.sha1(b'blob '+str(len(b)).encode('ascii')+b'\0'+b).hexdigest()==oid,'source blob mismatch: '+name);hashes[name]=sha(b)
def manifest(m):return sha((json.dumps(m,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode())
projected={k:v for k,v in hashes.items() if k not in changed}
need(len(projected)==int(expected_count) and manifest(projected)==expected_projection,'unchanged source projection mismatch')
product_head='60022c0f52a8b45c0b4be4b6fb82e69e92852a4a';product_tree='706241ee3d2a612792960de3cec400e82e8388b4';product_map='4cff092c1e819f96a0ef562db58b0162ebcf1a201aa730a3d3f6b232c35494dd';product_count='5438'
need(re.fullmatch('[a-f0-9]{40}',product_head) and re.fullmatch('[a-f0-9]{40}',product_tree) and re.fullmatch('[a-f0-9]{64}',product_map) and product_count.isdecimal(),'unbound product review pins')
need(git('rev-parse','HEAD~2').decode().strip()==product_head and git('rev-parse',product_head+'^{tree}').decode().strip()==product_tree,'exact product grandparent mismatch')
change=git('diff','--no-renames','--name-status','-z','HEAD~2','HEAD^');need(sha(change)==expected_source_delta,'source-only QA delta mismatch')
rows=change.split(b'\0');need(rows[-1]==b'' and len(rows)%2==1,'malformed QA delta')
qa={rows[i+1].decode('utf-8','strict'):rows[i].decode('ascii','strict') for i in range(0,len(rows)-1,2)}
need(len(qa)==(len(rows)-1)//2 and set(qa.values())<={'A','M'} and all(k.startswith('qa-work/') or k in ('bob-python/tests/test_program_browser_race070.py', 'bob-python/tests/test_program_pilot_ui070.py', 'bob-python/tests/test_research_multifacet063.py') and qa[k]=='M' for k in qa),'QA-only source delta required')
orig={k:v for k,v in projected.items() if k not in qa}
for k,v in qa.items():
 if v=='M':orig[k]=sha(git('cat-file','blob','HEAD~2:'+k))
need(len(orig)==int(product_count) and manifest(orig)==product_map,'restored exact product projection mismatch')
product_proof={'product_head':product_head,'product_tree':product_tree,'product_count':len(orig),'product_map':manifest(orig),'source_only_delta_sha256':sha(change)}
need(len(hashes)==len(projected)+len(changed),'activation path count mismatch')
projection_bytes=(json.dumps(projected,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode()
need(sha(projection_bytes)==expected_projection,'projection bytes mismatch')
pathlib.Path(projection_path).write_bytes(projection_bytes)
print(json.dumps({**product_proof,'status':'PASS_EXACT_RELEASE_PROJECTION','delta_sha256':sha(raw_delta),'projected_count':len(projected),'projected_sha256':manifest(projected),'tracked_count':len(hashes),'full_source_manifest_sha256':manifest(hashes)},sort_keys=True))
'@ | python - "$PWD" $exactRoot '34cc1cd1bc1cc96c395f099667598d9fc6050db9c71cfaff5a7705fd474485b3' $ExpectedProjection $ExpectedCount "$proof/exact-projection-map.json" $SourceDelta | Tee-Object "$proof/exact-projection.txt"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
Copy-Item "$proof/exact-projection.txt" "$proof/source-proof.txt"
if ((Get-FileHash "$exactRoot/bob-python/browser_file_choice_memory069.py").Hash -ne '950b7b6b76a8d0819890f54e46a20e97c78e86d02feea4c2078d96da6fa9e273') { throw 'known exact QA-only history correction absent' }
if ((Get-FileHash "$exactRoot/bob-python/tests/test_program_browser_race070.py").Hash.ToLowerInvariant() -ne '934c838ab6974536411a1bd1ca01b8caabdd6f509d6bb57b1ba31700a26fdb0b') { throw 'approved QA-only panel race correction absent' }
if ((Get-FileHash "$exactRoot/bob-python/tests/test_research_multifacet063.py").Hash.ToLowerInvariant() -ne '5e4fbaf07d50f227692d979da343faf1f7b291c086e43622937eda1a565c0f15') { throw 'approved QA-only D1 expectation correction absent' }
if ((Get-FileHash "$exactRoot/bob-python/tests/test_program_pilot_ui070.py").Hash.ToLowerInvariant() -ne '685e6c86ce338a89d0b4242fa18975d1ae99e3eec2141bdbd6ddecc9d1247de5') { throw 'approved QA-only canonical workspace fixture absent' }
if ((Get-FileHash "$exactRoot/qa-work/certainty074/fixture074.py").Hash.ToLowerInvariant() -ne 'fb4dc8e5dbbb20e549cadbcb32d000debbd36c93502ab3f028f45b67015f25eb') { throw 'approved exact certainty companion absent' }
Set-Location $exactRoot
python -m pip install --disable-pip-version-check playwright==1.62.0
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$env:PLAYWRIGHT_BROWSERS_PATH="$env:RUNNER_TEMP/bob-final-browser"
python -m playwright install chromium
if ($LASTEXITCODE) { exit $LASTEXITCODE }
curl.exe -fsSL --retry 2 --max-time 300 https://download.blender.org/release/Blender4.3/blender-4.3.2-windows-x64.zip -o blender.zip
if ((Get-FileHash blender.zip).Hash -ne '933a62a770c941e316535f893629ff106ddd2aa5a956f0081ec557439073d4f6') { throw 'Blender archive mismatch' }
tar -xf blender.zip
if ($LASTEXITCODE) { exit $LASTEXITCODE }
$env:BOB_QA_BLENDER = (Resolve-Path blender-4.3.2-windows-x64/blender.exe).Path
$env:PATH = "$(Split-Path $env:BOB_QA_BLENDER);$env:PATH"
# The exact trusted Godot archive/hash already used in the 0.59 final engine gate.
curl.exe -fsSL --retry 2 --max-time 240 https://github.com/godotengine/godot-builds/releases/download/4.8-stable/Godot_v4.8-stable_win64.exe.zip -o gd.zip
if ($LASTEXITCODE) { exit $LASTEXITCODE }
if ((Get-FileHash gd.zip).Hash -ne 'a7e86c1dcbf8a1846f5f26c3d35a2bdd222459b5fc74c52f13f4422941e38001') { throw 'Godot archive mismatch' }
Expand-Archive gd.zip -DestinationPath gd
$godot = Get-ChildItem gd -Recurse -Filter '*win64_console.exe' -File | Select-Object -First 1
if (-not $godot) { $godot = Get-ChildItem gd -Recurse -Filter '*win64.exe' -File | Select-Object -First 1 }
if (-not $godot) { throw 'No Godot executable' }
$env:BOB_GODOT_TEST_EXE = $godot.FullName
if (-not $env:ANDROID_HOME) { throw 'Android SDK not available on Windows runner' }
if (-not $env:JAVA_HOME_21_X64) { throw 'JDK21 not available on Windows runner' }
$env:JAVA_HOME = $env:JAVA_HOME_21_X64
$env:PATH = "$env:JAVA_HOME/bin;$env:PATH"
$sdkmanager = Get-ChildItem $env:ANDROID_HOME -Filter sdkmanager.bat -Recurse -File | Select-Object -First 1
if (-not $sdkmanager) { throw 'Android SDK manager unavailable' }
if (-not (Test-Path "$env:ANDROID_HOME/platforms/android-35/android.jar")) { & $sdkmanager.FullName "--sdk_root=$env:ANDROID_HOME" 'platforms;android-35'; if($LASTEXITCODE){exit $LASTEXITCODE} }
if (-not (Test-Path "$env:ANDROID_HOME/build-tools/36.0.0/lib/d8.jar")) { & $sdkmanager.FullName "--sdk_root=$env:ANDROID_HOME" 'build-tools;36.0.0'; if($LASTEXITCODE){exit $LASTEXITCODE} }
$env:BOB_DOCX_REQUIRE_APK = '1'
$env:BOB_COMPOSE_REQUIRE_APK = '1'
node --version | Tee-Object "$proof/node.txt"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
& "$env:JAVA_HOME/bin/java.exe" -version 2>&1 | Tee-Object "$proof/jdk.txt"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
cd bob-python
python -c "import docx_program069 as d, shutil, os; assert d.toolchain_status() and shutil.which('blender') and shutil.which('node') and os.path.isfile(os.environ['BOB_GODOT_TEST_EXE'])"
if ($LASTEXITCODE) { exit $LASTEXITCODE }
python -m unittest discover -s tests -v 2>&1 | Tee-Object "$proof/regression.log"
$suite=$LASTEXITCODE
# With the actual configured toolchains and full checkout, skipped
# tests are a gate failure, not a way to count an incomplete suite.
$summary=Select-String -Path "$proof/regression.log" -Pattern '^OK(?: \(.*\))?$' | Select-Object -Last 1
if (($suite -eq 0) -and ((-not $summary) -or ($summary.Line.Trim() -ne 'OK'))) { $suite=1; Write-Host 'Full regression did not report unqualified OK (check skipped tests).' }
$summaryLines=Select-String -Path "$proof/regression.log" -Pattern '^Ran [0-9]+ tests? in |^OK(?: \(.*\))?$|^FAILED(?: \(.*\))?$'
$summaryLines | ForEach-Object {$_.Line} | Set-Content -Encoding utf8 "$proof/regression-summary.txt"
if ($suite -eq 0 -and -not (Select-String -Path "$proof/regression-summary.txt" -Pattern '^Ran 2267 tests in ')) {$suite=1}
"full-regression=$suite" | Tee-Object "$proof/status.txt"
$cases=@(
  @("web_capability066","webcap066"), @("presetlocal066","presetlocal066"),
  @("workshop_generator066","workshop066"), @("naturalcomposition066","naturalcomposition066"),
  @("modelreopen054","modelreopen054"), @("modelmaterial067","modelmaterial067"),
  @("task_status067","taskstatus067"), @("copytests067","copytests067"),
  @("goal_flow068","goalflow068"), @("goal_repair_follow068","goalrepairfollow068"),
  @("wav_trim_follow068","wavtrimfollow068"), @("goal_report068","goalreport068"),
  @("codinggoal068","codinggoal068"), @("scenegoal068","scenegoal068"),
  @("radialgoal068","radialgoal068"), @("goal_public068","goalpublic068"),
  @("research_report068","report068"),
  @("app_intent069","appintent069"), @("native_compose_intent069","nativecomposeintent069"),
  @("file_choice_memory069","filechoice069"), @("branch_transfer069","branchtransfer069"),
  @("goal_selective_recheck069","goalselective069"), @("parametricrevision069","parametricrevision069"),
  @("glbfitdims069","glbfitdims069"), @("javagraph069","javagraph069"),
  @("godotstart069","godotstart069"), @("research_recovery_body069","recoverybody069"),
  @("research_twoquestions069","twoquestions069")
)
$failed=$suite
foreach ($entry in $cases) {
  $case=$entry[0]
  $prefix=$entry[1]
  $out="$proof/$case"
  New-Item -ItemType Directory -Force $out | Out-Null
  python "browser_$case.py" 2>&1 | Tee-Object "$out/ui.txt"
  $rc=$LASTEXITCODE
  "$case ui=$rc" | Tee-Object -Append "$proof/status.txt"
  # Collect only known synthetic fixture outputs, including actual downloaded bytes.
  foreach ($extension in @("png","html","zip","txt","wav","glb","apk","csv","json")) {
    Copy-Item "$prefix*.$extension" $out -ErrorAction SilentlyContinue
  }
  if ($rc) {$failed=1}
}
# Integrated 071 cross-owner boundary checks; bounded synthetic local data only.
Set-Location $exactRoot
$env:PYTHONPATH="$PWD/bob-python;$PWD/bob-python/tests;$PWD/qa-work;$PWD/qa-work/handoff071;$PWD/qa-work/revision071"
$focusRoot="$env:RUNNER_TEMP/bob-final-071-focus"
New-Item -ItemType Directory -Force "$focusRoot/project","$focusRoot/local-appdata" | Out-Null
$env:BOB071_TEST_ROOT="$focusRoot/project"
$env:HOME=$focusRoot
$env:USERPROFILE=$focusRoot
$env:LOCALAPPDATA="$focusRoot/local-appdata"
foreach ($case in @('test_document_build_owner071.py','handoff071/test_handoff_stage07_scope071.py','revision071/windows_revision071_ui.py')) {
  python "qa-work/$case" 2>&1 | Tee-Object -Append "$proof/shared-owner071.log"
  $rc=$LASTEXITCODE
  "$case shared-owner=$rc" | Tee-Object -Append "$proof/status.txt"
  if ($rc) {$failed=1}
}
# Actual final source 0.72 scope, pin, memory and cross-owner fixtures.
# The old source overlays are NOT applied. Each case uses a new local fixture/profile.
$env:PYTHONPATH="$PWD/bob-python;$PWD/bob-python/tests;$PWD/qa-work;$PWD/qa-work/revision071;$PWD/qa-work/browser-scope072;$PWD/qa-work/browser-pin072"
$env:BOB_DISPOSABLE_HISTORY='1'
$new=@(
  @('scope-http','browser-scope072/test_scope_http072.py','','PASS actual authenticated scope changes'),
  @('scope-ui','browser-scope072/windows_scope072_ui.py','--browser','PASS actual Windows Chromium same-owner visible local-only scope toggle'),
  @('pin-http','browser-pin072/test_pin_removal072.py','','PASS actual authenticated HTTP expired nonselectable'),
  @('memory-browser-http','browser-pin072/test_browser_memory_bridge072.py','','PASS composed authenticated local memory/browser owner'),
  @('pin-memory-ui','browser-pin072/windows_pin_ui072.py','','PASS actual Windows Chromium composed local memory/browser owner'),
  @('own-name-ui','browser_own_name072.py','','PASS native Windows Chromium ordinary own-name source/correction'),
  @('context072','browser_required_context072.py','','PASS actual Windows UI combined context and current owner:')
)
foreach ($entry in $new) {
  $case=$entry[0];$script=$entry[1];$argument=$entry[2]
  $sourceRoot="$env:RUNNER_TEMP/bob-final073-$case"
  New-Item -ItemType Directory -Force "$sourceRoot/project","$sourceRoot/local-appdata" | Out-Null
  $env:BOB071_TEST_ROOT="$sourceRoot/project";$env:HOME=$sourceRoot;$env:USERPROFILE=$sourceRoot;$env:LOCALAPPDATA="$sourceRoot/local-appdata"
  # Playwright's browser install occurred in original runner home; retain the exact installed path below.
  $out="$proof/$case";New-Item -ItemType Directory -Force $out | Out-Null
  if ($case -eq 'context072') { $env:BOB_TEST_ONLY='1';$env:BOB_QA_PROOF_DIR=$out }
  if ($argument) { python "qa-work/$script" $argument 2>&1 | Tee-Object "$out/ui.txt" }
  else { python "qa-work/$script" 2>&1 | Tee-Object "$out/ui.txt" }
  $rc=$LASTEXITCODE
  if ($rc -eq 0 -and -not (Select-String -Path "$out/ui.txt" -SimpleMatch $entry[3])) {$rc=1}
  if ($case -eq 'context072') {
    if ($rc -eq 0 -and -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS actual Windows UI synthetic managed transport:')) {$rc=1}
    Remove-Item Env:BOB_TEST_ONLY -ErrorAction SilentlyContinue
    Remove-Item Env:BOB_QA_PROOF_DIR -ErrorAction SilentlyContinue
  }
  "$case final073=$rc" | Tee-Object -Append "$proof/status.txt"
  if ($rc) {$failed=1}
}
# Integrated 073 regression: source-only QA; never reapply product overlays.
# 073 dialog proof: exact synthetic host reads + real Chromium static visibility.
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work/dialog073"
$out="$proof/dialog073";New-Item -ItemType Directory -Force $out | Out-Null
python -B qa-work/dialog073/host_dialog073.py 2>&1 | Tee-Object "$out/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0) {
  $r=Get-Content "$out/ui.txt" -Raw | ConvertFrom-Json
  if ($r.cases.Count -ne 6 -or $r.direct.Count -ne 2 -or $r.exact_trace.Count -ne 14 -or $r.local_only_extra_gets -ne 0 -or $r.local_followups -ne 2) {$rc=1}
}
if ($rc -eq 0) {
  python -B qa-work/dialog073/chromium_static073.py 2>&1 | Tee-Object -Append "$out/ui.txt"
  $rc=$LASTEXITCODE
  if ($rc -eq 0 -and -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS Chromium actual frozen static visibility')) {$rc=1}
}
"dialog073 final073=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}

# Existing locally verified capability literal + unfulfilled-goal + PC source handoff.
# New source/SDK assertions are real local tool results, no new model or remote call.
$env:PYTHONPATH="$exactRoot/bob-python"
$focusRoot="$env:RUNNER_TEMP/bob-final073-host"
New-Item -ItemType Directory -Force "$focusRoot/project","$focusRoot/local-appdata" | Out-Null
$env:BOB071_TEST_ROOT="$focusRoot/project";$env:HOME=$focusRoot;$env:USERPROFILE=$focusRoot;$env:LOCALAPPDATA="$focusRoot/local-appdata"
$out="$proof/capability073";New-Item -ItemType Directory -Force $out | Out-Null
python -B qa-work/host073/capability/test_actual.py 2>&1 | Tee-Object "$out/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0) {
  $r=Get-Content "$out/ui.txt" -Raw | ConvertFrom-Json
  if ($r.locked_cases -ne 18 -or $r.rows.Count -ne 18 -or ($r.rows | Where-Object {-not $_.pass}) -or $r.records.Count -ne 2 -or $r.model_used -or -not $r.original_exact) {$rc=1}
}
"capability073 final073=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
$out="$proof/unfulfilled073";New-Item -ItemType Directory -Force $out | Out-Null
python -B qa-work/host073/unfulfilled/run.py 2>&1 | Tee-Object "$out/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0) {
  $r=Get-Content "$out/ui.txt" -Raw | ConvertFrom-Json
  if ($r.total -ne 9 -or $r.pass -ne 9 -or ($r.rows | Where-Object {-not $_.pass}) -or $r.actual_model_inference) {$rc=1}
}
"unfulfilled073 final073=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
$out="$proof/handoff073";New-Item -ItemType Directory -Force $out | Out-Null
python -B qa-work/host073/test_pc_handoff073.py --root "$exactRoot" 2>&1 | Tee-Object "$out/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0) {
  $r=Get-Content "$out/ui.txt" -Raw | ConvertFrom-Json
  if ($r.status -ne 'PASS_EXISTING_AUTHENTICATED_PC_HANDOFF' -or $r.rows.Count -ne 2 -or $r.model_used -or $r.remote_dispatch -or $r.user_data) {$rc=1}
}
"handoff073 final073=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}

# Exact previously proven Windows native NTFS and Chromium selected-project diagnostics.
# Parent projection map was independently emitted and checked against the pinned final source.
$out="$proof/signature073";New-Item -ItemType Directory -Force $out | Out-Null
python -B qa-work/signature073/windows_root_binding073.py 2>&1 | Tee-Object "$out/ui-result.log"
$rc=$LASTEXITCODE
if ($rc -eq 0) {
  $r=Get-Content "$out/ui-result.log" -Raw | ConvertFrom-Json
  if ($r.status -ne 'PASS_ACTUAL_WINDOWS_EXPECTED_ROOT' -or -not $r.native_windows -or -not $r.open_gap_held_before_child_or_file -or -not $r.originals_unchanged) {$rc=1}
}
"signature-root073 final073=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
python -B qa-work/signature073/browser_signature_graph073.py --source "$exactRoot" --map "$proof/exact-projection-map.json" --map-sha $ExpectedProjection --source-count $ExpectedCount --fixtures "$exactRoot/qa-work/signature073/independent-fixtures.json" --proof-dir "$out" 2>&1 | Tee-Object "$out/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0) {
  $r=Get-Content "$out/ui.txt" -Raw | ConvertFrom-Json
  if ($r.status -ne 'PASS_EXPLICIT_PROJECT_SIGNATURE_GRAPH' -or -not $r.native_windows -or -not $r.actual_browser -or -not $r.browser_version -or $r.source_map_sha -ne $ExpectedProjection -or $r.source_paths -ne [int]$ExpectedCount -or $r.records.Count -ne 4 -or $r.project_writes -or $r.model_used -or -not $r.sensitive_history.raw_marker_absent) {$rc=1}
}
"signature-browser073 final073=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
# Accepted 074 actual native/Chromium fixture families; no product patch replay.
Set-Location $exactRoot
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work;$exactRoot/qa-work/certainty074"
$out="$proof/certainty074";New-Item -ItemType Directory -Force $out | Out-Null
python -B qa-work/certainty074/windows074.py --proof-dir "$out" 2>&1 | Tee-Object "$out/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0 -and -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS actual Windows Chromium UI certainty source continuity')) {$rc=1}
"certainty074 final074=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work;$exactRoot/qa-work/owner074"
$out="$proof/owner074";New-Item -ItemType Directory -Force $out | Out-Null
python -B qa-work/owner074/windows074.py --proof-dir "$out" 2>&1 | Tee-Object "$out/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0 -and -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS actual Windows Chromium UI immediate owner continuity')) {$rc=1}
"owner074 final074=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work;$exactRoot/qa-work/arithmetic074"
$out="$proof/arithmetic074";New-Item -ItemType Directory -Force $out | Out-Null
python -B qa-work/arithmetic074/windows074.py --proof-dir "$out" 2>&1 | Tee-Object "$out/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0 -and -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS actual Windows Chromium UI deterministic arithmetic ownership')) {$rc=1}
"arithmetic074 final074=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work;$exactRoot/qa-work/details074"
$out="$proof/details074";New-Item -ItemType Directory -Force "$out/host","$out/browser" | Out-Null
python -B qa-work/details074/probe.py 2>&1 | Tee-Object "$out/host/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0 -and -not (Select-String -Path "$out/host/ui.txt" -SimpleMatch 'PASS actual host signed browser eight sources')) {$rc=1}
if ($rc -eq 0) {
  python -B qa-work/details074/windows074.py "$out/browser" 2>&1 | Tee-Object "$out/browser/ui.txt"
  $rc=$LASTEXITCODE
  if ($rc -eq 0 -and -not (Select-String -Path "$out/browser/ui.txt" -SimpleMatch 'PASS actual Windows Chromium Bob UI signed direct eight sources')) {$rc=1}
}
if ($rc -eq 0) {
  python -B qa-work/details074/chromium074.py "$out/oracle" 2>&1 | Tee-Object "$out/oracle-ui.txt"
  $rc=$LASTEXITCODE
  if ($rc -eq 0 -and -not (Select-String -Path "$out/oracle-ui.txt" -SimpleMatch 'PASS actual Chromium static details visibility eight documents')) {$rc=1}
}
if ($rc -eq 0) {
@'
import json,pathlib,sys,hashlib
p=pathlib.Path(sys.argv[1]);out=p.parent/'native-runtime';out.mkdir(exist_ok=True)
b=(p/'browser/evidence.txt').read_bytes();o=(p/'oracle/oracle.txt').read_bytes();x=json.loads(b);oracle=json.loads(o)
cases=x['cases'];pairs=x['committed_pairs'];expected=['archive','openfalse','nested','firstsummary','nosummary','hiddenancestor','malformed','ordinary']
assert [c['id'] for c in cases]==expected==[c['id'] for c in oracle['rows']]
assert len(pairs)==14 and len([t for t in pairs if t['kind']=='share'])==8 and len([t for t in pairs if t['kind']=='stream'])==6
assert x['exact_trace']==[['details-fixture.example.org','/'+c] for c in expected] and x['local_only_extra_gets']==0 and x['owner_reset'] and not oracle['requests'] and oracle['explicit_open_close_verified']
def emit(name,value):
 raw=(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'))+'\n').encode();assert len(raw)<32768;(out/name).write_bytes(raw)
for i,c in enumerate(cases):
 share=next(t for t in pairs if t['kind']=='share' and t['pair'][1]['anchor']==c['source']);follow=[t for t in pairs if t['kind']=='stream' and t['pair'][1]['anchor']==c['source']]
 assert share['scope']=='local_only' and share['pair'][0]['content']=='Przenieś do rozmowy odczyt: '+c['url'] and len(follow)==int(c['followup'] is not None)
 emit('details074-'+c['id']+'.txt',{'case':c,'actual_share':share,'actual_local_followups':follow,'actual_oracle':oracle['rows'][i]})
emit('details074-windows-summary.txt',{'browser':x['browser'],'oracle_browser':oracle['browser'],'actual_committed_pairs':len(pairs),'exact_trace':x['exact_trace'],'local_only_extra_gets':0,'owner_reset':True,'explicit_open_close_verified':True,'original_browser_evidence_sha256':hashlib.sha256(b).hexdigest(),'original_oracle_sha256':hashlib.sha256(o).hexdigest()})
'@ | python - $out
$rc=$LASTEXITCODE
}
"details074 final074=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work;$exactRoot/qa-work/pending-health-windows074"
$env:BOB_NATIVE_HEALTH_QA='1';$out="$proof/health074";New-Item -ItemType Directory -Force $out | Out-Null
python -B qa-work/pending-health-windows074/windows_pending_health074.py 2>&1 | Tee-Object "$out/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0 -and -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS actual Windows protected pending health lifecycle')) {$rc=1}
Remove-Item Env:BOB_NATIVE_HEALTH_QA -ErrorAction SilentlyContinue
"health074 final074=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
$env:PYTHONPATH="$exactRoot/bob-python;$exactRoot/qa-work;$exactRoot/qa-work/photo-square-aspect074"
$out="$proof/aspect074";New-Item -ItemType Directory -Force $out | Out-Null
$env:BOB_ASPECT074_PROOF=$out;$env:BOB_ASPECT074_REVIEWED_NATIVE_GATE='1'
$env:BOB_ASPECT074_BASELINE_PY="$exactRoot/final075-material-photo-baseline.py"
if (Test-Path -LiteralPath $env:BOB_ASPECT074_BASELINE_PY) { throw 'baseline temp already exists' }
@'
import hashlib,pathlib,subprocess,sys
repo,path=sys.argv[1:];commit='8781b99921403f4fffbe1442b7ab144912d8b6ad'
assert subprocess.check_output(['git','-C',repo,'rev-parse',commit+'^{tree}']).decode().strip()=='c3aaa2f881ea5a200e7084a54f745b04f6bc9c65'
data=subprocess.check_output(['git','-C',repo,'cat-file','blob',commit+':bob-python/material_photo.py']);assert hashlib.sha256(data).hexdigest()=='d04ca922b2b62f3eeee9ca11a43ead53cd33cc58704327cbc6891c1da584874c';pathlib.Path(path).write_bytes(data)
'@ | python - $env:GITHUB_WORKSPACE $env:BOB_ASPECT074_BASELINE_PY
if ($LASTEXITCODE) { exit $LASTEXITCODE }
python -B qa-work/photo-square-aspect074/windows_aspect074.py 2>&1 | Tee-Object "$out/ui.txt"
$rc=$LASTEXITCODE
if ($rc -eq 0 -and -not (Select-String -Path "$out/ui.txt" -SimpleMatch 'PASS ASPECT074 actual Windows Chromium six exact map sets')) {$rc=1}
New-Item -ItemType Directory -Force "$proof/native-runtime" | Out-Null
foreach ($f in @('aspect074-cases.json','aspect074-negative.json')) { if (-not (Test-Path "$out/$f" -PathType Leaf)) {$rc=1} else {Copy-Item "$out/$f" "$proof/native-runtime/windows-$f.txt"} }
Remove-Item -LiteralPath $env:BOB_ASPECT074_BASELINE_PY -Force
if (Test-Path -LiteralPath $env:BOB_ASPECT074_BASELINE_PY) {$rc=1}
Remove-Item Env:BOB_ASPECT074_BASELINE_PY,Env:BOB_ASPECT074_PROOF,Env:BOB_ASPECT074_REVIEWED_NATIVE_GATE -ErrorAction SilentlyContinue
"aspect074 final074=$rc" | Tee-Object -Append "$proof/status.txt"
if ($rc) {$failed=1}
if ($failed) { exit 1 }
