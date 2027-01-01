"""QA only: isolated source snapshot and five exact source patches, no network."""
import hashlib,json,subprocess,sys
from pathlib import Path
s=lambda b:hashlib.sha256(b).hexdigest()
H=Path(__file__).resolve().parent
base_raw=(H/'base-map.json').read_bytes();assert s(base_raw)=='98a4c697af391066a65c8549b325b0c0feef4825b8cc3891909ea42e5820b66d'
proj_raw=(H/'projected-map.json').read_bytes();assert s(proj_raw)=='35921684c1d5dc8acdb931e76e3910ec2bef7f0ffe1e10251af04684a20b7075'
base=json.loads(base_raw);projected=json.loads(proj_raw);delta=json.loads((H/'delta.json').read_bytes());assert len(base)==5409 and len(projected)==5411 and len(delta)==5
root=Path(sys.argv[1]).resolve(strict=True);assert root.is_dir() and root!=Path.cwd().resolve() and H.is_relative_to(root)
for n,h in base.items():p=root/n;assert p.is_file() and not p.is_symlink() and s(p.read_bytes())==h,n
for n,r in delta.items():
 p=root/n;assert ((s(p.read_bytes()) if p.is_file() else None)==r['before']) and not p.is_symlink(),n
 patch=H/r['patch'];assert s(patch.read_bytes())==r['patch_sha'];assert n.startswith('bob-android/src/pl/localagent/ai/') and n.endswith('.java')
 for args in (['--dry-run'],[]):subprocess.run(['patch','--batch','--forward','--fuzz=0','--no-backup-if-mismatch','-p1',*args,'-i',str(patch)],cwd=root,check=True)
 assert s(p.read_bytes())==r['after'] and p.stat().st_size==r['bytes'];base[n]=r['after']
assert base==projected
for n,h in projected.items():p=root/n;assert not p.is_symlink() and s(p.read_bytes())==h,n
assert set(p.relative_to(root).as_posix() for p in (root/'bob-android').rglob('*') if p.is_file())=={n for n in projected if n.startswith('bob-android/')}
assert set(p.relative_to(root).as_posix() for p in (root/'bob-python').rglob('*') if p.is_file())=={n for n in projected if n.startswith('bob-python/')}
print(json.dumps({'status':'PASS exact stage3 + five isolated Java source patches','paths':len(projected),'sha256':s(proj_raw)},sort_keys=True))
