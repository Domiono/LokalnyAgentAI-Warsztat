"""Exact trusted git objects, source-only addition scope, disposable overlay; for reviewed hosted QA only."""
import hashlib,json,re,subprocess,sys,os
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
repo,dest,baseline,proof,head,before,after,parent,ptree,vmanifest,marker=sys.argv[1:]
repo=Path(repo).resolve(strict=True);dest=Path(dest).resolve();baseline=Path(baseline).resolve();proof=Path(proof).resolve(strict=True)
base='e6ce22406e33b08050c9a2c697af98d687902362';btree='e30302b3304f95331d42d5a4bfa40b57a807f259'
first='155dfc60f16408b8c71569a9683ac1a797066315';first_tree='1f84a2de56f3dac2a0ab47570e2f1a889e58d72e'
original_parent='abe60d74f93713cca8903aafb791564c22b7e0c5';original_tree='9cb66c25db0d27b615098edaf1910b5df6304063'
assert all(re.fullmatch('[a-f0-9]{40}',x)for x in(head,before,after,parent,ptree)) and head==after and before==parent
assert not dest.exists() and not baseline.exists() and dest.parent==baseline.parent and repo not in dest.parents
def git(*a):return subprocess.check_output(['git','-C',str(repo),*a],timeout=90)
assert git('rev-parse','HEAD').decode().strip()==head and git('rev-parse','HEAD^').decode().strip()==parent and git('rev-parse','HEAD~2').decode().strip()==first and git('rev-parse','HEAD~3').decode().strip()==original_parent and git('rev-parse','HEAD~4').decode().strip()==base
assert git('rev-parse',base+'^{tree}').decode().strip()==btree and git('rev-parse',parent+'^{tree}').decode().strip()==ptree and git('rev-parse',first+'^{tree}').decode().strip()==first_tree and git('rev-parse',original_parent+'^{tree}').decode().strip()==original_tree
scope='qa-work/photo-square-aspect074/'
def blob(commit,n):return git('cat-file','blob',commit+':'+n)
old_act={'.github/workflows/bob-photo-square-aspect074-native.yml','qa-work/pracus-photo-square-aspect074-native.txt'}
act={'.github/workflows/bob-photo-square-aspect074-picker-r2-native.yml','qa-work/pracus-photo-square-aspect074-picker-r2-native.txt'}
assert set(git('diff','--name-status','--no-renames',parent,head).decode().splitlines())=={'A\t'+n for n in act}
assert sha(blob(head,'qa-work/pracus-photo-square-aspect074-picker-r2-native.txt'))==marker
assert set(git('diff','--name-status','--no-renames',original_parent,first).decode().splitlines())=={'A\t'+n for n in old_act}
assert sha(blob(first,'.github/workflows/bob-photo-square-aspect074-native.yml'))=='17a94c0187c866002e60306d62030e6482381290b12b74a760e13962ef7db55f'
assert sha(blob(first,'qa-work/pracus-photo-square-aspect074-native.txt'))=='9a0dbfc08e2a21f280cd15166350e96c169843bc18924ee2318d62602e567118'
old_mf=blob(original_parent,scope+'manifest.sha256');assert sha(old_mf)=='c283e94890de9304fecce2f7e02a1cf3089c20e3a85fd51d3b523192339e0b9c'
old_entries={}
for line in old_mf.decode('ascii').splitlines():
 h,n=line.split('  ',1);assert n not in old_entries and sha(blob(original_parent,scope+n))==h;old_entries[n]=h
old_source={scope+n for n in old_entries}|{scope+'manifest.sha256'}
assert len(old_source)==20 and set(git('diff','--name-status','--no-renames',base,original_parent).decode().splitlines())=={'A\t'+n for n in old_source}
corrected={'android_aspect074.py','emit_proof074.py','README.md','manifest.sha256'}
assert set(git('diff','--name-status','--no-renames',first,parent).decode().splitlines())=={'M\t'+scope+n for n in corrected}|{'A\t'+scope+'prepare_aspect074_r2.py'}
mf=blob(parent,scope+'manifest.sha256');assert sha(mf)==vmanifest
entries={}
for line in mf.decode('ascii').splitlines():
 h,n=line.split('  ',1);assert re.fullmatch('[a-f0-9]{64}',h) and re.fullmatch('[A-Za-z0-9_.-]+',n) and n not in entries and n!='manifest.sha256'
 entries[n]=h;assert sha(blob(parent,scope+n))==h
source_paths={scope+n for n in entries}|{scope+'manifest.sha256'}
assert source_paths==old_source|{scope+'prepare_aspect074_r2.py'} and all(entries[n]==h for n,h in old_entries.items() if n not in corrected)
assert not git('diff','--name-only',base,head,'--','bob-android','bob-python','creative')
cmd=blob(head,'qa-work/geometry070/materialize_git_tree070.py')
assert sha(cmd)=='5e2d0303c56c3e80448e76e25361909f332bc3ca4e43e87ca81e62de1e9cf9d4'
ns={'__name__':'exact_git_snapshot'};exec(compile(cmd,'exact_git_snapshot','exec'),ns)
actual=ns['materialize'](repo,dest,head)
q=dest/scope;base_raw=(q/'base-map.json').read_bytes();assert sha(base_raw)=='aad12ca7c7c6c42eb8f111c7780df41deef794605e139a03c39a9e1b53c96364'
product=json.loads(base_raw);assert len(product)==5411 and len(actual)==5411+len(source_paths)+4 and set(actual)==set(product)|source_paths|old_act|act
assert all(actual[n]==h for n,h in product.items())
for n,h in entries.items():assert sha((q/n).read_bytes())==h
assert sha((q/'manifest.sha256').read_bytes())==vmanifest
baseline.mkdir();(baseline/'owned').write_text(head+'\n')
py=(dest/'bob-python/material_photo.py').read_bytes();java=(dest/'bob-android/src/pl/localagent/ai/PhotoMaterialEngine.java').read_bytes()
assert sha(py)=='d04ca922b2b62f3eeee9ca11a43ead53cd33cc58704327cbc6891c1da584874c' and sha(java)=='a55deb5eb9db91c97125941dcbf7326229c5cbc0d52af732f5653608e0fe5ca5'
(baseline/'material_photo_baseline074.py').write_bytes(py)
needle=b'final class PhotoMaterialEngine {';assert java.count(needle)==1
renamed=java.replace(needle,b'final class PhotoMaterialEngineBaseline074 {');(baseline/'PhotoMaterialEngineBaseline074.java').write_bytes(renamed)
subprocess.run([sys.executable,str(q/'materialize_overlay.py'),str(dest)],cwd=repo,check=True)
(proof/'source.txt').write_text(head+'\n');(proof/'source-parent.txt').write_text(parent+'\n')
binding={'head':head,'parent':parent,'parent_tree':ptree,'base':base,'base_tree':btree,'actual_tree':git('rev-parse','HEAD^{tree}').decode().strip(),'source_count':len(actual),'qa_manifest_sha256':vmanifest,'product_projection_sha256':'3b9ce5171db6e174661e180aacc52911e34c69b4444227cf74c2f925c94c9908','baseline_java_renamed_sha256':sha(renamed),'baseline_python_sha256':sha(py),'checkout_product_unchanged':True,'prior_failed_head':first,'prior_failed_tree':first_tree,'prior_original_parent':original_parent}
(proof/'source-proof.json').write_text(json.dumps(binding,indent=2,sort_keys=True)+'\n')
print(json.dumps(binding,sort_keys=True))
