"""QA only, full exact immutable stage3 source map."""
import hashlib,json,sys
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
root=Path(sys.argv[1]).resolve(strict=True)
assert root!=Path.cwd().resolve()
raw=Path(__file__).with_name("source-map.json").read_bytes()
assert sha(raw)=="98a4c697af391066a65c8549b325b0c0feef4825b8cc3891909ea42e5820b66d"
m=json.loads(raw);assert len(m)==5409
for rel,h in m.items():
 p=root/rel;assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,rel
print(json.dumps({"status":"PASS exact stage3 source map","paths":len(m),"sha256":sha(raw),"head":"2a024326791accd40e080d3933087180c00a69aa"},sort_keys=True))
