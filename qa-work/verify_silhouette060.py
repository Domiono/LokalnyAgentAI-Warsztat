import json,struct,math,collections
from pathlib import Path
def verify(path):
 raw=Path(path).read_bytes();magic,v,n=struct.unpack_from("<4sII",raw);assert magic==b"glTF" and v==2 and n==len(raw)<4*1024*1024
 length,kind=struct.unpack_from("<I4s",raw,12);assert kind==b"JSON"
 doc=json.loads(raw[20:20+length]);size,b=struct.unpack_from("<I4s",raw,20+length);assert b==b"BIN\0" and size==len(raw)-28-length
 data=raw[28+length:];assert doc["buffers"]==[{"byteLength":len(data)}]
 assert len(doc["meshes"])==1 and len(doc["materials"])==2 and len(doc["images"])==1
 assert doc["meshes"][0]["name"]=="sylwetka"
 edges=collections.Counter();vol=0;lo=[math.inf]*3;hi=[-math.inf]*3;tris=0
 for p in doc["meshes"][0]["primitives"]:
  a=doc["accessors"][p["attributes"]["POSITION"]];v=doc["bufferViews"][a["bufferView"]];start=v["byteOffset"];end=start+v["byteLength"]
  assert v["byteStride"]==32 and start%4==0 and end<=len(data)
  records=list(struct.iter_unpack("<8f",data[start:end]));assert len(records)==a["count"] and len(records)%3==0
  for k in range(3):lo[k]=min(lo[k],min(r[k] for r in records));hi[k]=max(hi[k],max(r[k] for r in records))
  for i in range(0,len(records),3):
   x,y,z=records[i:i+3];u=[y[k]-x[k] for k in range(3)];w=[z[k]-x[k] for k in range(3)]
   cross=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]
   assert sum(a*b for a,b in zip(cross,x[3:6]))>0 and abs(sum(v*v for v in x[3:6])-1)<1e-5
   corners=[tuple(round(v,6) for v in r[:3]) for r in (x,y,z)]
   for j in range(3):edges[tuple(sorted((corners[j],corners[(j+1)%3])))]+=1
   q,r,s=corners;cross=(r[1]*s[2]-r[2]*s[1],r[2]*s[0]-r[0]*s[2],r[0]*s[1]-r[1]*s[0]);vol+=sum(x*y for x,y in zip(q,cross))/6;tris+=1
 assert tris==240 and set(edges.values())=={2};assert abs(vol-.00675)<1e-7
 assert all(abs((b-a)-e)<1e-6 for a,b,e in zip(lo,hi,[.6,.45,.03])) and abs(lo[1])<1e-6
 v=doc["bufferViews"][doc["images"][0]["bufferView"]];png=data[v["byteOffset"]:v["byteOffset"]+v["byteLength"]];assert png[:8]==b"\x89PNG\r\n\x1a\n" and struct.unpack_from(">II",png,16)==(8,6)
 return {"triangles":tris,"watertight_after_weld":True,"volume_m3":vol,"dimensions_m":[b-a for a,b in zip(lo,hi)],"embedded_texture":[8,6],"bytes":len(raw)}
if __name__=="__main__":
 import sys
 print(json.dumps(verify(sys.argv[1]),indent=2))
