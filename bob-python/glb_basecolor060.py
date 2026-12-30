"""Small strict embedded PNG and TEXCOORD_0 reader for the local GLB preview."""
import math,struct
from glb_bounds059 import integer
from png_alpha056 import decode
from glb_transforms058 import vector
BAD="Nie przygotowałem kolorowego podglądu. Wymagam statycznego GLB z prostymi materiałami OPAQUE i osadzonym PNG RGB/RGBA 8-bit, UV0 float, bez przekształceń tekstury oraz kompresji."
def linear(x):return x/12.92 if x<=.04045 else ((x+.055)/1.055)**2.4
LUT=tuple(linear(i/255) for i in range(256))
def encode(x):
 x=min(1,max(0,x));s=12.92*x if x<=.0031308 else 1.055*x**(1/2.4)-.055
 return math.floor(255*s+.5)
def wrap(x,mode):
 if mode==33071:return min(1,max(0,x))
 if mode==10497:return x-math.floor(x)
 if mode==33648:
  x=x-2*math.floor(x/2);return x if x<=1 else 2-x
 raise ValueError(BAD)
class SurfaceReader:
 def __init__(self,doc,read,base,bs):
  self.doc,self.read,self.base,self.bs=doc,read,base,bs;self.tex={};self.mat={};self.total=0;self.uvtotal=0
 def get(self,name,index):
  row=self.doc[name][integer(index)]
  if not isinstance(row,dict) or row.get("extensions"):raise ValueError(BAD)
  return row
 def block(self,view,offset,span):
  vo=integer(view.get("byteOffset",0));vl=integer(view.get("byteLength"))
  if integer(view.get("buffer"))!=0 or vo+vl>self.bs or offset+span>vl:raise ValueError(BAD)
  data=self.read(self.base+vo+offset,span)
  if len(data)!=span:raise ValueError(BAD)
  return data
 def material(self,p):
  if "material" not in p:return ((1,1,1),None,10497,10497)
  i=integer(p["material"])
  if i in self.mat:return self.mat[i]
  m=self.get("materials",i)
  if m.get("alphaMode","OPAQUE")!="OPAQUE":raise ValueError(BAD)
  bc=m.get("pbrMetallicRoughness",{})
  if not isinstance(bc,dict) or bc.get("extensions"):raise ValueError(BAD)
  factor=vector(bc.get("baseColorFactor",[1,1,1,1]),4)
  if any(x<0 or x>1 for x in factor):raise ValueError(BAD)
  texture=None;ws=wt=10497
  if "baseColorTexture" in bc:
   info=bc["baseColorTexture"]
   if not isinstance(info,dict) or info.get("texCoord",0)!=0 or info.get("extensions"):raise ValueError(BAD)
   t=self.get("textures",info["index"]);src=integer(t["source"])
   if "sampler" in t:
    s=self.get("samplers",t["sampler"]);ws=integer(s.get("wrapS",10497));wt=integer(s.get("wrapT",10497))
   if ws not in (33071,10497,33648) or wt not in (33071,10497,33648):raise ValueError(BAD)
   if src not in self.tex:
    if len(self.tex)>=8:raise ValueError(BAD)
    img=self.get("images",src)
    if img.get("mimeType")!="image/png" or "uri" in img:raise ValueError(BAD)
    view=self.get("bufferViews",img["bufferView"]);n=integer(view["byteLength"])
    if not 33<=n<=4*1024*1024 or self.total+n>8*1024*1024 or "byteStride" in view:raise ValueError(BAD)
    raw=self.block(view,0,n);w,h,ch,pix,_,_=decode(raw)
    if ch not in (3,4) or self.total+n+len(pix)>8*1024*1024:raise ValueError(BAD)
    self.total+=n+len(pix);self.tex[src]=(w,h,ch,pix)
   texture=self.tex[src]
  result=(tuple(factor[:3]),texture,ws,wt);self.mat[i]=result;return result
 def add(self,p,count,ordered,out):
  if "COLOR_0" in p["attributes"]:raise ValueError(BAD)
  material=self.material(p);uv=None
  if material[1] is not None:
   a=self.get("accessors",p["attributes"]["TEXCOORD_0"])
   if a.get("componentType")!=5126 or a.get("type")!="VEC2" or a.get("normalized",False) or "sparse" in a or integer(a["count"])!=count:raise ValueError(BAD)
   v=self.get("bufferViews",a["bufferView"]);offset=integer(a.get("byteOffset",0));stride=integer(v.get("byteStride",8));span=(count-1)*stride+8
   if offset%4 or not 8<=stride<=252 or stride%4 or self.uvtotal+span>8*1024*1024:raise ValueError(BAD)
   data=self.block(v,offset,span);self.uvtotal+=span;uv={}
   for j in set(ordered):
    pair=struct.unpack_from("<2f",data,j*stride)
    if not all(math.isfinite(x) and abs(x)<=10000 for x in pair):raise ValueError(BAD)
    uv[j]=pair
  out.extend((material,tuple(uv[ordered[i+k]] for k in range(3)) if uv is not None else None) for i in range(0,len(ordered),3))
def color(face,u,v,w,l):
 (factor,texture,ws,wt),uv=face
 if texture is None:return bytes(encode(x*l) for x in factor)
 width,height,ch,pix=texture
 x=wrap(uv[0][0]*u+uv[1][0]*v+uv[2][0]*w,ws);y=wrap(uv[0][1]*u+uv[1][1]*v+uv[2][1]*w,wt)
 i=(min(height-1,int(y*height))*width+min(width-1,int(x*width)))*ch
 return bytes(encode(LUT[pix[i+c]]*factor[c]*l) for c in range(3))
