"""Public synthetic study preflight, standard library only."""
import hashlib,json,pathlib,sys,re,platform
P=pathlib.Path
def must(ok,msg):
 if not ok: raise RuntimeError(msg)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
HEX=re.compile(r'[0-9a-f]{64}')
def check(prop,splits,manifest,lock_sha):
 must(sha(prop/'manifest.json')==manifest,'study manifest pin')
 m=json.loads((prop/'manifest.json').read_text())
 for name,r in m['files'].items():
  p=prop/name
  must(not P(name).is_absolute() and '..' not in P(name).parts and p.is_file() and not p.is_symlink() and p.resolve().is_relative_to(prop.resolve()),'manifest path')
  must(p.stat().st_size==r['bytes'] and sha(p)==r['sha256'],'study exact '+name)
 # Root controls this six-file role directory (never final/OOD gold).
 files={'lock.json','calibration-blind.json','calibration-gold.json','final-blind.json','ood-blind.json'}
 must({x.name for x in splits.iterdir()}==files and all(x.is_file() and not x.is_symlink() for x in splits.iterdir()),'exact allowed split files')
 lock=splits/'lock.json';must(sha(lock)==lock_sha,'lock pin')
 l=json.loads(lock.read_text());w=prop/'runtime-wheels.json';r=json.loads(w.read_text())
 must(set(l)=={'status','splits','runtime','runtime_wheels_sha256','authority'} and l['status']=='ROOT_REVIEWED_SPLITS_AND_RUNTIME' and l['authority'] is False,'reviewed lock')
 must(l['runtime_wheels_sha256']==sha(w) and l['runtime']=={n:v['version'] for n,v in r['packages'].items()} and len(l['runtime'])==26,'26 wheel closure')
 must(set(l['splits'])=={'train','calibration','final','ood'},'split roles')
 for k,n in [('train',240),('calibration',80),('final',120),('ood',48)]:
  row=l['splits'][k];must(set(row)=={'blind_sha256','gold_sha256'} and all(isinstance(v,str) and HEX.fullmatch(v) for v in row.values()),'digest schema')
  path=(prop/'data' if k=='train' else splits)/(k+'-blind.json')
  must(sha(path)==row['blind_sha256'] and len(json.loads(path.read_text()))==n,'exact blind '+k)
  if k in ('train','calibration'):
   path=path.with_name(k+'-gold.json');must(sha(path)==row['gold_sha256'] and len(json.loads(path.read_text()))==n,'exact fit gold '+k)
 must(platform.machine()=='x86_64' and sys.version_info[:2]==(3,12),'exact host CPython3.12 x86_64')
 print('PRE-DOWNLOAD PASS exact reviewed 240/80/120/48; final/OOD blind-only; pinned 26 wheels')
if __name__=='__main__':check(P(sys.argv[1]),P(sys.argv[2]),sys.argv[3],sys.argv[4])
