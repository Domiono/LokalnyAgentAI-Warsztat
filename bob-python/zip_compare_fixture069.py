"""Real synthetic ZIP/APK metadata fixtures (never extracted by Bob)."""
import io,zipfile,struct,hashlib,sys
from pathlib import Path
def make(entries,comment=b''):
 b=io.BytesIO()
 with zipfile.ZipFile(b,"w") as z:
  for name,body in entries:
   info=zipfile.ZipInfo(name,date_time=(2020,1,1,0,0,0));info.compress_type=zipfile.ZIP_STORED;info.create_system=3
   z.writestr(info,body)
  z.comment=comment
 return b.getvalue()
def name(i):
 return f"assets/section_{i%127:03d}/"+("detail_0123456789_"*5)+f"{i:05d}.txt"
def body(i):return struct.pack("<I",i)
def pair(n=18000):
 # Reversed directory order checks exact smallest samples, not first seen.
 old=[(name(i),body(i)) for i in range(n)]
 new=[(name(i),body(i+100000 if i%19==0 else i)) for i in range(n-1500)]
 new += [("new/"+name(i),body(i)) for i in range(1500)]
 old += [("assets/żółty.txt",b"old"),("assets/folder/",b"")]
 new += [("assets/żółty.txt",b"new"),("assets/folder/",b"")]
 return make(reversed(old)),make(reversed(new))
def invalid_cases():
 base=make([("good.txt",b"data")])
 central=base.index(b"PK\x01\x02")
 def edit(offset,data):
  b=bytearray(base);b[central+offset:central+offset+len(data)]=data;return bytes(b)
 return {
 "traversal.zip":make([("../bad",b"x")]),
 "duplicate.zip":make([("same.txt",b"x"),("SAME.txt",b"y")]),
 "directoryduplicate.zip":make([("same/",b""),("same",b"x")]),
 "emptycomponent.zip":make([("bad//path",b"x")]),
 "backslash.zip":edit(46,b"go\\d.txt"),
 "control.zip":make([("bad\x7fpath",b"x")]),
 "encrypted.zip":edit(8,struct.pack("<H",1)),
 "method.zip":edit(10,struct.pack("<H",99)),
 "symlink.zip":edit(38,struct.pack("<I",0xa000<<16)),
 "badlength.zip":edit(28,struct.pack("<H",400)),
 "badutf8.zip":edit(46,b"\xffood.txt")[:central+8]+struct.pack("<H",0x800)+edit(46,b"\xffood.txt")[central+10:],
 "truncated.zip":base[:-1],
 }
def cases():
 a,b=pair()
 return {"old.zip":a,"new.zip":b,"small-old.zip":make([("a/",b""),("a/x.txt",b"x"),("beta.txt",b"data"),("z/dir///",b""),("żółty.txt",b"x")],b"tail PK\x05\x06 fake"),"small-new.zip":make([("a/x.txt",b"y"),("a/new.txt",b"x"),("żółty.txt",b"x"),("z/dir/",b"")]),**invalid_cases()}
if __name__=="__main__":
 d=Path(sys.argv[1]);d.mkdir(parents=True,exist_ok=True)
 for name,raw in cases().items():
  (d/name).write_bytes(raw);print(name,len(raw),hashlib.sha256(raw).hexdigest())
