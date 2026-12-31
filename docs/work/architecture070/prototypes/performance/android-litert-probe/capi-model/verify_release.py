from pathlib import Path
import hashlib, json, zipfile, struct, urllib.request
URL='https://github.com/google-ai-edge/LiteRT-LM/releases/download/v0.21.0/litert_lm_c_api-1.2.0.zip'
SIZE=136488313
SHA='798d425d570e70a2d505e64e22658cd7791cbc449259e2b40b15c0268faf03b7'
NATIVE={
  'lib/android_arm64/liblitert-lm.so':(20175712,'d2b3a55166ccb14c81ce8042b713abf4f53d471fc6eb7e95fa71a919dda6a11b',183),
  'lib/android_x86_64/liblitert-lm.so':(26116896,'8b81f73b347f043e70fe6c63fb3fba647dfe5f0b8a065acdf14153df24b4e5da',62)}
def digest(p):
    with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main(path):
    if not path.exists():
        temp=path.with_suffix('.partial')
        try:
            with urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'Bob-audit/1','Accept-Encoding':'identity'}),timeout=30) as r:
                if not r.url.startswith(('https://github.com/','https://release-assets.githubusercontent.com/')):raise ValueError('unexpected redirect')
                n=0
                with temp.open('xb') as f:
                    while True:
                        b=r.read(1024*1024)
                        if not b:break
                        n+=len(b)
                        if n>SIZE:raise ValueError('oversize')
                        f.write(b)
            if temp.stat().st_size!=SIZE or digest(temp)!=SHA:raise ValueError('Integrity failure')
            temp.rename(path)
        finally:temp.unlink(missing_ok=True)
    if path.stat().st_size!=SIZE or digest(path)!=SHA:raise ValueError('Integrity failure before open')
    root=Path('build/vendor')
    with zipfile.ZipFile(path) as z:
        names=z.namelist()
        if len(names)!=231 or len(names)!=len(set(names)) or z.testzip() is not None:raise ValueError('Archive CRC/shape')
        for f,(size,h,abi) in NATIVE.items():
            b=z.read(f)
            if len(b)!=size or hashlib.sha256(b).hexdigest()!=h or b[:6]!=b'\x7fELF\x02\x01' or struct.unpack_from('<H',b,18)[0]!=abi:raise ValueError('Native input mismatch')
        files=[]
        for i in z.infolist():
            if i.is_dir():continue
            f=i.filename
            if f not in NATIVE and not f.startswith(('include/','licenses/')) and f!='LICENSE':continue
            if f.startswith('/') or '..' in Path(f).parts:raise ValueError('Unsafe member')
            b=z.read(f)
            target=root/f;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(b)
            files.append({'path':f,'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()})
        print(json.dumps({'bundle_bytes':SIZE,'bundle_sha256':SHA,'crc_all':True,'selected':files},indent=2))
if __name__=='__main__':
    import sys
    main(Path(sys.argv[1] if len(sys.argv)>1 else 'litert_lm_c_api-1.2.0.zip'))
