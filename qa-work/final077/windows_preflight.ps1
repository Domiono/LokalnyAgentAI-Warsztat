param([Parameter(Mandatory=$true)][string]$ExpectedParent,[Parameter(Mandatory=$true)][string]$ExpectedTree,[Parameter(Mandatory=$true)][string]$ExpectedProjection,[Parameter(Mandatory=$true)][string]$ExpectedCount,[Parameter(Mandatory=$true)][string]$SourceDelta)
New-Item -ItemType Directory -Force result | Out-Null
$proof=(Resolve-Path result).Path
$parent=$ExpectedParent
if ($parent -notmatch '^[a-f0-9]{40}$' -or (git rev-parse 'HEAD^').Trim() -ne $parent) { throw 'reviewed parent mismatch' }
if ((git diff --name-status HEAD^ HEAD -- qa-work/pracus-windows078-probe.txt).Trim() -ne "A`tqa-work/pracus-windows078-probe.txt") { throw 'release marker must be newly added' }
if ((git rev-parse "$parent^{tree}").Trim() -ne $ExpectedTree) { throw 'reviewed parent tree mismatch' }
git rev-parse 'HEAD^' | Tee-Object "$proof/source-parent.txt"
git rev-parse HEAD | Tee-Object result/source.txt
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
