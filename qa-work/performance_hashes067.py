"""Emit checkout-specific exact source/fixture hashes before QA marker injection."""
from pathlib import Path
import hashlib,json,os
root=Path(__file__).resolve().parents[1]
spec=json.loads((root/"qa-work/performance_cases067.json").read_text())
paths=set(spec["source_files"])
for name,row in spec.items():
 if not isinstance(row,dict):continue
 for key in ("ui","runtime","windows_unit","windows_ui"):
  if key in row:paths.add(row[key])
print("commit",os.getenv("GITHUB_SHA","local"),flush=True)
for path in sorted(paths):
 p=root/path
 assert p.is_file(),path
 print(hashlib.sha256(p.read_bytes()).hexdigest(),path,flush=True)
