"""QA only: verify all exact base bytes, apply six frozen patches on disposable copy."""
import hashlib,json,subprocess,sys
from pathlib import Path
def sha(b):return hashlib.sha256(b).hexdigest()
here=Path(__file__).resolve().parent
base_raw=(here/"base-map.json").read_bytes();assert sha(base_raw)=="aa096e85f2f244ccdd4671b6fa5f2efbac0eab97ad41e77d4da15a276a8ed27a"
base=json.loads(base_raw);assert len(base)==5404
raw=(here/"copy-map.json").read_bytes();assert sha(raw)=="310d84cdcff24c2b741b72075668396ce7d7b5044f299a65db4b2450bf46f668"
m=json.loads(raw);delta=m["delta"];assert len(delta)==6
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
assert len(base)==5406
for rel,h in base.items():assert sha((root/rel).read_bytes())==h,rel
projected=(json.dumps(base,sort_keys=True,indent=2,ensure_ascii=False)+"\n").encode()
assert sha(projected)=="03c4c0d52a0556ee56274d0ce21b97e4493c9457151dfddd1e79cb5a7bbf3b86"
print(json.dumps({"status":"PASS exact six frozen patches and complete product projection","paths":len(base),"sha256":sha(projected),"base":"966c62f79c2f19dc84ffdf05579a5f2ef748a001"},sort_keys=True))
