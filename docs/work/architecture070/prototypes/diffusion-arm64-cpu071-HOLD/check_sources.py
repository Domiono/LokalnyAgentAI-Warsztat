"""Verify real git trees and working bytes, excluding three explicit uninitialized gitlinks."""
import hashlib,json,pathlib,subprocess,sys,os
P=json.loads(pathlib.Path(__file__).with_name('pins.json').read_text())
def run(repo,*args):
    return subprocess.check_output(['git','-C',str(repo),*args])
def sha_file(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def check(repo,key):
    pin=P[key]; repo=pathlib.Path(repo)
    assert run(repo,'rev-parse','HEAD').decode().strip()==pin['commit']
    assert run(repo,'rev-parse','HEAD^{tree}').decode().strip()==pin['tree']
    assert sha_file(repo/'LICENSE')==pin['license_sha256']
    links={}
    for line in run(repo,'ls-tree','-rz','HEAD').split(b'\0'):
        if not line:continue
        info,raw=line.split(b'\t',1);mode,kind,oid=info.decode().split()
        path=repo/raw.decode()
        if kind=='commit':
            links[raw.decode()]=oid
            continue
        if mode=='120000' and key=='ggml' and raw==b'.pi/SYSTEM.md' and path.is_symlink() and os.readlink(path)=='gg/SYSTEM.md':
            data=os.readlink(path).encode()
        elif mode in ('100644','100755') and not path.is_symlink() and path.is_file():
            data=path.read_bytes()
        else:
            raise ValueError(f'not an approved tracked blob: {raw!r}')
        assert hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest()==oid, raw
    assert not run(repo,'status','--porcelain','--untracked-files=all'),key
    if key=='sd':
        assert links==dict(P['excluded_gitlinks'],ggml=P['ggml']['commit'])
        for d in P['excluded_gitlinks']:assert not any((repo/d).iterdir())
        for f,h in P['vendor_notices'].items():assert sha_file(repo/f)==h
    else: assert not links
def check_all(root):
    root=pathlib.Path(root)
    for folder,key in [('upstream','sd'),('upstream/ggml','ggml')]:
        check(root/folder,key)
    print('PASS 2 exact source trees, tracked bytes, licenses, gitlink exclusion')
if __name__=='__main__':check_all(sys.argv[1])
