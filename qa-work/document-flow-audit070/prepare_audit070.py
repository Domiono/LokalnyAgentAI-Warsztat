"""Reconstruct source-only audit assets from pinned text. No build or external writes."""
import hashlib,io,json,base64,zipfile,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
REPO=ROOT.parents[1]
import document_graph070 as g
def sha(b):return hashlib.sha256(b).hexdigest()
def decode(x):
 raw=base64.b64decode(x['base64'],validate=True)
 assert len(raw)==x['bytes'] and sha(raw)==x['sha256'];return raw
def main():
 audit=json.loads((ROOT/'AUDIT-FILES.json').read_text())
 for n,h in audit['files'].items():assert sha((REPO/n).read_bytes())==h,n
 print('PASS exact staged audit text/source files',len(audit['files']),flush=True)
 lock=json.loads((ROOT/'BASE-FILES.json').read_text())
 for n,h in lock['files'].items():assert sha((REPO/n).read_bytes())==h,n
 print('PASS exact base dependency files',len(lock['files']),flush=True)
 prior=json.loads((ROOT/'GOAL-MEMBERS.json').read_text())
 assert sha((ROOT/'prior-proof/manifest.json').read_bytes())==prior['previous_manifest_sha256']
 assert sha((ROOT/'prior-proof/build-extension-manifest.json').read_bytes())==prior['build_extension_sha256']
 raw=base64.b64decode((ROOT/'native-generator/document-flow-template070.b64').read_text().strip(),validate=True)
 assert sha(raw)==prior['native_template_sha256']
 with zipfile.ZipFile(io.BytesIO(raw)) as z:
  assert len(z.namelist())==4 and len(set(z.namelist()))==4
  for n in z.namelist():assert z.read(n)==(ROOT/'template'/Path(n).name).read_bytes()
 (ROOT/'native-generator/document-flow-template070.zip').write_bytes(raw)
 folder=ROOT/'artifacts';folder.mkdir(exist_ok=True)
 for i in range(1,6):
  expected=prior['goals'][str(i)];goal_raw=(ROOT/f'goals/app{i}.json').read_bytes();assert sha(goal_raw)==expected['goal_sha256']
  goal=json.loads(goal_raw);raw=g.source_archive(goal);assert g.source_goal(raw)==goal
  with zipfile.ZipFile(io.BytesIO(raw)) as z:assert {n:sha(z.read(n)) for n in z.namelist()}==expected['source_member_sha256']
  (folder/f'app{i}-goal.json').write_bytes(goal_raw);(folder/f'app{i}-source.zip').write_bytes(raw)
  print('PASS reconstructed exact source members',i,sha(raw),flush=True)
 vectors=json.loads((ROOT/'TEST-VECTORS.json').read_text())
 for n,x in vectors['files'].items():assert n.startswith('bobdoc070-') and '/' not in n;decode(x)
 for app in vectors['apps']:
  for out in app['outputs']:
   if out['export']:decode(out['export'])
 print('PASS all locked synthetic file/output SHA and bytes; source-only templates',flush=True)
if __name__=='__main__':main()
