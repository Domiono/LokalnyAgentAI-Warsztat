"""Pure Python exact unified diff application for disposable Windows/Linux source projection."""
import hashlib,json,re,sys
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
here=Path(__file__).resolve().parent
def apply(raw,patch,dest):
 old=raw.splitlines(keepends=True);lines=patch.splitlines(keepends=True)
 assert lines[0]==('--- a/'+dest+'\n').encode() and lines[1]==('+++ b/'+dest+'\n').encode()
 out=[];pos=0;i=2;hunks=0
 while i<len(lines):
  m=re.fullmatch(rb'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@[^\n]*\n',lines[i]);assert m
  oi=int(m[1])-1;oldn=int(m[2] or 1);ni=int(m[3])-1;newn=int(m[4] or 1);assert oi>=pos and oi<=len(old)
  out.extend(old[pos:oi]);pos=oi;assert len(out)==ni;i+=1;a=b=0
  while i<len(lines) and not lines[i].startswith(b'@@ '):
   l=lines[i];assert l[:1] in (b' ',b'-',b'+') and l.endswith(b'\n')
   if l[:1]!=b'+':assert pos<len(old) and old[pos]==l[1:];pos+=1;a+=1
   if l[:1]!=b'-':out.append(l[1:]);b+=1
   i+=1
  assert (a,b)==(oldn,newn);hunks+=1
 assert hunks>0;out.extend(old[pos:]);return b''.join(out)
def main(root):
 root=Path(root).resolve(strict=True);assert root!=Path.cwd().resolve() and here.is_relative_to(root)
 base_raw=(here/'base-map.json').read_bytes();projected_raw=(here/'projected-map.json').read_bytes()
 assert sha(base_raw)=='aad12ca7c7c6c42eb8f111c7780df41deef794605e139a03c39a9e1b53c96364' and sha(projected_raw)=='3b9ce5171db6e174661e180aacc52911e34c69b4444227cf74c2f925c94c9908'
 m=json.loads(base_raw);target=json.loads(projected_raw);rows=json.loads((here/'delta.json').read_bytes())
 names={'bob-android/src/pl/localagent/ai/MainActivity.java','bob-android/src/pl/localagent/ai/PhotoMaterialEngine.java','bob-python/gui.py','bob-python/material_photo.py','creative/material_photo.py'}
 assert len(m)==len(target)==5411 and len(rows)==5 and {r['dest']for r in rows}==names
 for n,h in m.items():
  p=root/n;assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,n
 for r in rows:
  p=root/r['dest'];raw=p.read_bytes();q=here/r['patch'];assert sha(raw)==r['before'] and sha(q.read_bytes())==r['patch_sha']
  b=apply(raw,q.read_bytes(),r['dest']);assert sha(b)==r['after'] and len(b)==r['bytes'];p.write_bytes(b);m[r['dest']]=r['after']
 assert m==target
 for n,h in m.items():assert sha((root/n).read_bytes())==h,n
 for prefix in ('bob-android/','bob-python/','creative/'):assert {p.relative_to(root).as_posix() for p in (root/prefix).rglob('*') if p.is_file()}=={n for n in target if n.startswith(prefix)}
 print(json.dumps({'status':'PASS exact stage3 five aspect patches','paths':len(target),'sha256':sha(projected_raw)},sort_keys=True))
if __name__=='__main__':main(sys.argv[1])
