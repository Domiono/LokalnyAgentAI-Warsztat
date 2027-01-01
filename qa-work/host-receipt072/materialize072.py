"""One-shot QA overlay only, exact immutable source parent and additions; no model/network."""
import hashlib,json,os,subprocess,sys
from pathlib import Path,PurePosixPath
PARENT='a27654992c22dfbb2e24ee605e3397552c94cb34'
TREE='05a66b822b13419df834b9cde7addc6b40867213'
PREFIX='qa-work/host-receipt072/'
WORKFLOW='.github/workflows/bob-host-draft-receipt072-QA.yml'
MARKER='qa-work/pracus-host-draft-receipt072-QA.txt'
def sha(b):return hashlib.sha256(b).hexdigest()
repo=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();head=sys.argv[3];expected=sys.argv[4]
def git(*args):return subprocess.check_output(['git',*args],cwd=repo)
def blob(path):return git('cat-file','blob',head+':'+path)
def safe(path):
    x=PurePosixPath(path)
    assert not x.is_absolute() and all(v not in ('','.','..') for v in x.parts) and '\\' not in path and ':' not in path
    return Path(*x.parts)
assert git('rev-parse','HEAD').decode().strip()==head
assert git('rev-parse','HEAD^').decode().strip()==PARENT
assert git('rev-parse',PARENT+'^{tree}').decode().strip()==TREE
assert not out.exists() and out!=repo and repo not in out.parents
manifest_raw=blob(PREFIX+'qa-files.json');assert sha(manifest_raw)==expected
pins=json.loads(manifest_raw);assert isinstance(pins,dict)
allowed={PREFIX+k for k in pins}|{PREFIX+'qa-files.json',WORKFLOW,MARKER}
diff=git('diff','--name-status','--no-renames',PARENT,head).decode().splitlines()
assert {x.split('\t',1)[1] for x in diff}==allowed and all(x.startswith('A\t') for x in diff) and len(diff)==len(allowed)
for path,digest in pins.items():assert sha(blob(PREFIX+path))==digest
base=json.loads(blob(PREFIX+'base-map.json'));delta=json.loads(blob(PREFIX+'overlay-delta.json'))
assert len(base)==5396 and len(delta)==11
entries={}
for line in git('ls-tree','-r','-z',PARENT).split(b'\0'):
    if not line:continue
    meta,rawpath=line.split(b'\t',1);mode,kind,oid=meta.decode('ascii').split()
    path=rawpath.decode('utf-8');safe(path)
    assert mode in ('100644','100755') and kind=='blob' and path not in entries
    entries[path]=(mode,oid)
assert set(entries)==set(base)
out.mkdir(parents=True)
# Batch exact Git blobs avoid checkout CRLF conversions and read every tracked source path.
proc=subprocess.Popen(['git','cat-file','--batch'],cwd=repo,stdin=subprocess.PIPE,stdout=subprocess.PIPE)
try:
    for path in sorted(entries):
        mode,oid=entries[path]
        proc.stdin.write((oid+'\n').encode());proc.stdin.flush()
        header=proc.stdout.readline().decode().strip().split();assert len(header)==3 and header[:2]==[oid,'blob']
        size=int(header[2]);assert 0<=size<=128*1024*1024
        raw=proc.stdout.read(size);assert len(raw)==size and proc.stdout.read(1)==b'\n' and sha(raw)==base[path]
        dst=out/safe(path);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
        if mode=='100755':dst.chmod(0o755)
finally:
    proc.stdin.close();assert proc.wait(timeout=20)==0
for path,item in delta.items():
    dst=out/safe(path)
    before=item['before'];assert (not dst.exists() if before is None else sha(dst.read_bytes())==before)
    raw=blob(PREFIX+'delta-source/'+path);assert sha(raw)==item['after']
    dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(raw)
for k in pins:
    if k.startswith('qa-work/'):
        dst=out/safe(k);assert not dst.exists();dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes(blob(PREFIX+k))
projected={**base,**{k:v['after'] for k,v in delta.items()}}
assert len(projected)==5402 and all(sha((out/safe(k)).read_bytes())==v for k,v in projected.items())
print('PASS exact stage4 5396 base, isolated overlay5402, 11 reviewed changed paths, QA-only additions verified')
