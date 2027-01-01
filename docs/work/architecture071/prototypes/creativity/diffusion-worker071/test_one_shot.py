"""Local actual ZIP extraction and strict native receipt parser negatives. No emulator or fake native proof."""
import hashlib,json,pathlib,tempfile,zipfile,stat
from provision_sdk import check_archive,unpack
from verify_native_proof import verify
def expect_hold(fn):
    try:fn()
    except (ValueError,RuntimeError,FileNotFoundError):return
    raise AssertionError('unsafe fixture accepted')
def zip_case(p,entries):
    with zipfile.ZipFile(p,'w') as z:
        for name,value in entries.items():
            if isinstance(value,tuple):
                i=zipfile.ZipInfo(name);i.create_system=3;i.external_attr=(stat.S_IFLNK|0o777)<<16;z.writestr(i,value[1])
            else:z.writestr(name,value)
    return {'name':'fixture','bytes':p.stat().st_size,'official_sha1':hashlib.sha1(p.read_bytes()).hexdigest(),'revision':'2','max_unpacked':100000}
def main():
    with tempfile.TemporaryDirectory() as td:
        d=pathlib.Path(td)
        p=d/'good.zip';meta=zip_case(p,{'x/source.properties':'Pkg.Revision=2\n','x/data.bin':b'abc'})
        check_archive(p,meta);root=unpack(p,d/'good',meta);assert (root/'data.bin').read_bytes()==b'abc'
        wrong=dict(meta,official_sha1='0'*40);expect_hold(lambda:check_archive(p,wrong))
        for i,entries in enumerate((
            {'x/source.properties':'Pkg.Revision=2','x/../escape':'bad'},
            {'x/source.properties':'Pkg.Revision=2','x/link':('link','../../escape')},
            {'x/source.properties':'Pkg.Revision=2','x/link':('link','data'),'x/link/z':'bad'},
            {'x/source.properties':'Pkg.Revision=2','y/second':'bad'},
            {'x/source.properties':'Pkg.Revision=3'},
            {'x/source.properties':'Pkg.Revision=2','x//alias':'bad'}
        )):
            p=d/f'bad{i}.zip';meta=zip_case(p,entries);check_archive(p,meta);expect_hold(lambda:unpack(p,d/f'bad{i}',meta))
        # Deliberately synthetic format-only positive; there is no actual native proof locally.
        proof=d/'fake.txt';sha='a'*64;size=12345
        lines=[f'worker_sha256={sha}',f'worker_bytes={size}','abi=x86_64','page_size=4096',
         'PASS actual no-weight worker missing new_sd_ctx=null generate_image=false images=null count=0 errors=2 loader=1 version=1 maxrss_kib=12000 elapsed_ms=42 output=none',
         'PASS actual no-weight worker empty_gguf new_sd_ctx=null generate_image=false images=null count=0 errors=1 loader=0 version=1 maxrss_kib=12345 elapsed_ms=43 output=none',
         *['HOLD private_fixture_scope output=none']*3,'HOLD unsupported_mode output=none',
         'PASS permissionless native QA: actual missing/empty model load held, null generation held, corrupt/symlink/existing/unsupported held, no result written']
        proof.write_text('\n'.join(lines)+'\n');assert verify(proof,sha,size)['missing']['errors']==2
        for index,text in ((0,'worker_sha256='+'b'*64),(2,'abi=arm64-v8a'),(3,'page_size=8192'),(4,lines[4].replace('errors=2','errors=0')),(5,lines[5].replace('version=1','version=0')),(4,lines[4].replace('maxrss_kib=12000','maxrss_kib=524289')),(5,lines[5].replace('elapsed_ms=43','elapsed_ms=15001')),(6,'PASS fake'),(9,'HOLD unknown')):
            data=list(lines);data[index]=text;proof.write_text('\n'.join(data)+'\n');expect_hold(lambda:verify(proof,sha,size))
    print('PASS actual ZIP guard 1 synthetic archive extract/7 negatives; synthetic native proof parser positive/9 negatives only; NOT actual Android runtime')
if __name__=='__main__':main()
