from pbr_project_fixture062 import png,FILES as BAD
n=8
FILES={"material/basecolor.png":png(n,n,3,bytes([180,55,35]*(n*n))),
       "material/normal.png":png(n,n,3,bytes([128,128,255]*(n*n))),
       "material/roughness.png":png(n,n,1,bytes([128]*(n*n))),
       "material/height.png":png(n,n,1,bytes([128]*(n*n)))}
FILES.update({k.replace("material/","bad/"):v for k,v in BAD.items()})
def verify(raw):
 from png_alpha056 import decode
 w,h,c,p,_,_=decode(raw);assert (w,h,c)==(648,320,4)
 def at(x,y):return tuple(p[(y*w+x)*4:(y*w+x)*4+4])
 for x in (160,488):
  r,g,b,a=at(x,147);assert r>g*1.25 and g>b and a==255,(x,at(x,147))
 assert at(324,147)==(0,0,0,0)
 assert any(at(x,147)!=at(x+328,147) for x in range(80,240))
 return at(160,147),at(488,147)
