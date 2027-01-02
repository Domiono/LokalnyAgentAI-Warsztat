"""QA-only exact source projection; applies five reversible nonlogger patches solely to disposable tree."""
import hashlib,json,subprocess,sys
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
here=Path(__file__).resolve().parent;base_raw=(here/"base-map.json").read_bytes();projected_raw=(here/"projected-map.json").read_bytes();assert sha(base_raw)=="dbad313a2081eff59e418c6b794fd1e2d245d9a6e3e5256c34dd2886a68b0c23" and sha(projected_raw)=="0080a6ae2ba7c31cf22cb0d338dae356d18ddaf37de9488f6a8d40a4ae763686"
base=json.loads(base_raw);projected=json.loads(projected_raw);rows=json.loads((here/"delta.json").read_bytes());assert len(base)==5410 and len(projected)==5412 and len(rows)==5 and len({r["dest"] for r in rows})==5
root=Path(sys.argv[1]).resolve(strict=True);assert root.is_dir() and root!=Path.cwd().resolve() and here.is_relative_to(root)
for n,h in base.items():
 p=root/n;assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,n
for r in rows:
 n=r["dest"];p=root/n;assert n.startswith("bob-android/src/pl/localagent/ai/") and n.endswith(".java") and not p.is_symlink() and (sha(p.read_bytes()) if p.is_file() else None)==r["before"]
 patch=here/r["patch"];assert sha(patch.read_bytes())==r["patch_sha"]
 for opts in (["--dry-run"],[]):subprocess.run(["patch","--batch","--forward","--fuzz=0","--no-backup-if-mismatch","-p1",*opts,"-i",str(patch)],cwd=root,check=True)
 assert sha(p.read_bytes())==r["after"] and p.stat().st_size==r["bytes"];base[n]=r["after"]
assert base==projected
for n,h in projected.items():p=root/n;assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h
for prefix in ("bob-android/","bob-python/"):assert {p.relative_to(root).as_posix() for p in (root/prefix).rglob("*") if p.is_file()}=={n for n in projected if n.startswith(prefix)}
print(json.dumps({"status":"PASS exact stage2 five nonlogger product-only QA patches","paths":len(projected),"sha256":sha(projected_raw)},sort_keys=True))
