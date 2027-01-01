"""QA only: verify all exact base bytes, apply six frozen patches on disposable copy."""
import hashlib,json,subprocess,sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
here=Path(__file__).resolve().parent
base_raw=(here/"base-map.json").read_bytes();assert sha(base_raw)=="4364ad8eb9a0753af43ea7a0da9e4bc1d759c17e49e3c19c138e53407454cd19"
base=json.loads(base_raw);assert len(base)==5409
raw=(here/"copy-map.json").read_bytes();assert sha(raw)=="8a408df63da3901a7128a053833415a8f1066856343f3a22e7b6665175621159"
m=json.loads(raw);delta=m["delta"];assert len(delta)==2
root=Path(sys.argv[1]).resolve(strict=True)
assert root!=Path.cwd().resolve() and root.is_dir()
for rel,h in base.items():
 p=root/rel;assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,rel
for rel,row in delta.items():
 p=root/rel
 assert (sha(p.read_bytes()) if p.is_file() else None)==row["before"],rel
 patch=here/(rel.replace("/","_")+".patch")
 for args in (["--dry-run"],[]):
  subprocess.run(["patch","--batch","--fuzz=0","-p1",*args,"-i",str(patch)],cwd=root,check=True)
 assert sha(p.read_bytes())==row["after"] and p.stat().st_size==row["bytes"],rel
 base[rel]=row["after"]
assert len(base)==5410
for rel,h in base.items():assert sha((root/rel).read_bytes())==h,rel
projected=(json.dumps(base,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
assert sha(projected)=="800d7f6e648d435ca943371347e07d1e9196dfaccbb83688d70135c1962e9928"
print(json.dumps({"status":"PASS exact two frozen patches and complete product projection","paths":len(base),"sha256":sha(projected),"base":"22c8af11fdd29c7004ab556256328b2407210cd2"},sort_keys=True))
