"""QA-only exact Git blob bytes, never checkout/modify the worktree."""
import argparse,hashlib,json,re,subprocess
from pathlib import Path
p=argparse.ArgumentParser()
p.add_argument('--commit',required=True);p.add_argument('--tree',required=True);p.add_argument('--map',type=Path,required=True);p.add_argument('--map-sha',required=True);p.add_argument('--out',type=Path,required=True)
a=p.parse_args()
assert re.fullmatch('[0-9a-f]{40}',a.commit) and re.fullmatch('[0-9a-f]{40}',a.tree)
sha=lambda b:hashlib.sha256(b).hexdigest()
raw=a.map.read_bytes();assert sha(raw)==a.map_sha
m=json.loads(raw);assert len(m)==5406
assert subprocess.check_output(['git','rev-parse',a.commit+'^{tree}']).decode().strip()==a.tree
assert not a.out.exists();a.out.mkdir(parents=True)
root=a.out.resolve(strict=True)
for path,digest in sorted(m.items()):
    parts=path.split('/')
    assert len(path)<=500 and all(x not in ('','.','..') and '\\' not in x and ':' not in x for x in parts) and re.fullmatch('[0-9a-f]{64}',digest)
    target=root.joinpath(*parts)
    assert target.resolve().is_relative_to(root) and not target.exists()
    b=subprocess.check_output(['git','cat-file','blob',a.commit+':'+path],timeout=20)
    assert sha(b)==digest,(path,'exact bytes mismatch')
    target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
assert all(sha((root/path).read_bytes())==digest for path,digest in m.items())
print(json.dumps({'commit':a.commit,'tree':a.tree,'map_sha':a.map_sha,'paths_verified':len(m)}))
