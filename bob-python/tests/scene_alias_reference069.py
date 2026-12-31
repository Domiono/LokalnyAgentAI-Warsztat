"""Exact previous deployed scene validator for tests only."""
import io,json,struct
from scene_render066 import parse,inspect,pairs,decode,inspect_stream,BAD
def old_scene(raw):
 doc,chunk=parse(raw);n=struct.unpack_from("<I",raw,12)[0]
 if n>80000:raise ValueError(BAD)
 json.loads(raw[20:20+n],object_pairs_hook=pairs)
 tris=[];m={};inspect(lambda i,n:raw[i:i+n],len(raw),triangles=tris,metrics=m)
 if not 1<=len(tris)<=20000 or max(m["dims"])<.001 or max(m["dims"])>100 or any(abs(v)>100 for v in m["lo"]+m["hi"]):raise ValueError(BAD)
 imgs=doc.get("images",[])
 if not isinstance(imgs,list) or len(imgs)>8:raise ValueError(BAD)
 data=chunk[8:];total=0
 for im in imgs:
  if not isinstance(im,dict) or set(im)-{"mimeType","bufferView","name","extras"}:raise ValueError(BAD)
  idx=im["bufferView"]
  if type(idx) is not int or not 0<=idx<len(doc["bufferViews"]):raise ValueError(BAD)
  v=doc["bufferViews"][idx]
  if type(v.get("buffer")) is not int or v["buffer"]!=0 or "byteStride" in v:raise ValueError(BAD)
  start=v.get("byteOffset",0);length=v["byteLength"]
  if type(start) is not int or type(length) is not int or start<0 or length<16 or start+length>doc["buffers"][0]["byteLength"]:raise ValueError(BAD)
  b=data[start:start+length]
  if im["mimeType"]=="image/png":w,h,*_=decode(b)
  elif im["mimeType"]=="image/jpeg":
   w,h,p,c,_,ori=inspect_stream(io.BytesIO(b))
   if p!=8 or c not in (1,3) or ori not in (None,1) or not b.endswith(b"\xff\xd9"):raise ValueError(BAD)
  else:raise ValueError(BAD)
  if not 1<=w<=1024 or not 1<=h<=1024:raise ValueError(BAD)
  total+=w*h
  if total>4*1024*1024:raise ValueError(BAD)
 return tris,m,{"embedded_images":len(imgs),"decoded_texels_bound":total}