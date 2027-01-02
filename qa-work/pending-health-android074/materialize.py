"""QA-only exact source overlays; verify all source bytes, then strict unified diff."""
import hashlib,json,re,sys
from pathlib import Path
here=Path(__file__).resolve().parent
def sha(x):return hashlib.sha256(x).hexdigest()
def patch(old,text):
    lines=old.decode('utf-8').splitlines(keepends=True)
    source=text.splitlines(keepends=True);assert source[0].startswith('--- ') and source[1].startswith('+++ ')
    out=[];pos=0;i=2
    while i<len(source):
        m=re.fullmatch(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@[^\n]*\n',source[i]);assert m,source[i]
        start,cnt=int(m[1]),int(m[2] or 1);off=0 if start==0 else start-1
        assert pos<=off<=len(lines);out.extend(lines[pos:off]);pos=off;i+=1
        seen=added=0
        while i<len(source) and not source[i].startswith('@@ '):
            mode=source[i][0];line=source[i][1:]
            if mode in (' ','-'):assert pos<len(lines) and lines[pos]==line;pos+=1;seen+=1
            if mode in (' ','+'):out.append(line);added+=1
            assert mode in (' ','-','+');i+=1
        assert seen==cnt and added==int(m[4] or 1)
    out.extend(lines[pos:]);return ''.join(out).encode('utf-8')
def main(root):
    root=root.resolve(strict=True);assert root!=Path.cwd().resolve()
    old=(here/'base-map.json').read_bytes();assert sha(old)=='dbad313a2081eff59e418c6b794fd1e2d245d9a6e3e5256c34dd2886a68b0c23'
    base=json.loads(old);assert len(base)==5410
    cm=json.loads((here/'copy-map.json').read_bytes());project=json.loads((here/'projected-map.json').read_bytes())
    for rel,h in base.items():
        p=root/rel;assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==h,rel
    for row in cm:
        rel=row['path'];p=root/rel;before=p.read_bytes() if p.exists() else b''
        assert (sha(before) if p.exists() else None)==row['before']==base.get(rel),rel
        data=patch(before,(here/(p.name+'.patch')).read_bytes().decode('utf-8'))
        assert sha(data)==row['after'] and len(data)==row['bytes'];p.write_bytes(data);base[rel]=sha(data)
    assert base==project
    for rel,h in base.items():assert sha((root/rel).read_bytes())==h,rel
    print('PASS exact base+disposable overlay',len(cm),len(base),sha((here/'projected-map.json').read_bytes()))
if __name__=='__main__':main(Path(sys.argv[1]))
