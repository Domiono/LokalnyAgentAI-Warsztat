import io,json,hashlib,zipfile
from material_jobs import png_bytes
from png_alpha056 import decode
Q="Utworz wieksza teksture z probki PNG sample.png rozmiar 128 px"
BAD=Q.replace("sample.png","tiny.png")
def fixture():
 raw=bytes((17*x+37*y+(x*y)%57+c*23)%256 for y in range(64) for x in range(64) for c in range(3))
 return png_bytes(64,64,raw,3)
FILES={"sample.png":fixture(),"tiny.png":png_bytes(16,16,bytes([20,30,40])*256,3)}
def verify(data):
 with zipfile.ZipFile(io.BytesIO(data)) as z:
  assert set(z.namelist())=={"basecolor.png","report.json"}
  r=json.loads(z.read("report.json"));w,h,c,p,*_=decode(z.read("basecolor.png"))
 assert (w,h,c)==(128,128,3) and r["source_pixels"]==[64,64] and r["target_pixels"]==[128,128]
 assert r["opposite_edge_max_difference"]==0 and len(r["patch_origins"])==16 and len({tuple(v) for v in r["patch_origins"]})>8
 assert all(0<=a<=16 and 0<=b<=16 for a,b in r["patch_origins"])
 assert r["source_sha256"]==hashlib.sha256(FILES["sample.png"]).hexdigest()
 assert r["direct_patch_texel_count"]>1000 and r["direct_patch_texel_count"]<=r["source_palette_match_count"]
 for i in range(128):
  assert p[(i*128)*3:(i*128)*3+3]==p[(i*128+127)*3:(i*128+127)*3+3]
  assert p[i*3:i*3+3]==p[(127*128+i)*3:(127*128+i)*3+3]
 _,_,_,src,*_=decode(FILES["sample.png"])
 nearest=b"".join(src[((y//2)*64+x//2)*3:((y//2)*64+x//2)*3+3] for y in range(128) for x in range(128))
 repeated=b"".join(src[((y%64)*64+x%64)*3:((y%64)*64+x%64)*3+3] for y in range(128) for x in range(128))
 assert p!=nearest and p!=repeated
 assert hashlib.sha256(p).hexdigest()=="bdf7ada5ba95bdb9112461fc8921d0adc3991e673659978710b2e426a04ae14e"
 return r,p
