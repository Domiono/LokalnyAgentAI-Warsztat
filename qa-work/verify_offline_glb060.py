"""Read-only synthetic GLB validation, no product modules needed."""
import json,struct,math
from pathlib import Path
def verify(path):
    raw=Path(path).read_bytes()
    magic,v,n=struct.unpack_from("<4sII",raw);assert magic==b"glTF" and v==2 and n==len(raw)<4*1024*1024
    length,kind=struct.unpack_from("<I4s",raw,12);assert kind==b"JSON"
    doc=json.loads(raw[20:20+length]);size,b=struct.unpack_from("<I4s",raw,20+length);assert b==b"BIN\0" and size==len(raw)-28-length
    data=raw[28+length:];assert doc["buffers"]==[{"byteLength":len(data)}]
    assert len(doc["meshes"])==3 and len(doc["materials"])==3 and len(doc["images"])==1
    assert [n["name"] for n in doc["nodes"]]==["podstawa","slupek","uchwyt"]
    assert doc["materials"][0]["pbrMetallicRoughness"]["baseColorFactor"]==[.35,.35,.35,1]
    assert doc["materials"][1]["pbrMetallicRoughness"]["baseColorTexture"]["index"]==0
    assert all(abs(a-b)<1e-6 for a,b in zip(doc["materials"][2]["pbrMetallicRoughness"]["baseColorFactor"],[.304987314,.070360096,.014443844,1]))
    lo=[math.inf]*3;hi=[-math.inf]*3;triangles=0
    for i,mesh in enumerate(doc["meshes"]):
        p=mesh["primitives"][0];attrs=p["attributes"];assert p["mode"]==4 and set(attrs)=={"POSITION","NORMAL","TEXCOORD_0"}
        a=doc["accessors"][attrs["POSITION"]];v=doc["bufferViews"][a["bufferView"]];start=v["byteOffset"];end=start+v["byteLength"]
        assert v["byteStride"]==32 and start%4==0 and end<=len(data)
        records=list(struct.iter_unpack("<8f",data[start:end]));assert len(records)==a["count"] and len(records)%3==0
        for j in range(3):
            assert min(r[j] for r in records)==a["min"][j] and max(r[j] for r in records)==a["max"][j]
            lo[j]=min(lo[j],a["min"][j]);hi[j]=max(hi[j],a["max"][j])
        for j in range(0,len(records),3):
            x,y,z=records[j:j+3];u=[y[k]-x[k] for k in range(3)];w=[z[k]-x[k] for k in range(3)]
            cross=[u[1]*w[2]-u[2]*w[1],u[2]*w[0]-u[0]*w[2],u[0]*w[1]-u[1]*w[0]]
            assert sum(a*b for a,b in zip(cross,x[3:6]))>0 and abs(sum(v*v for v in x[3:6])-1)<1e-5
            assert all(math.isfinite(f) for r in (x,y,z) for f in r)
            triangles+=1
    assert triangles==120
    assert all(abs((b-a)-expected)<1e-6 for a,b,expected in zip(lo,hi,[.18,.3,.18])) and abs(lo[1])<1e-6
    v=doc["bufferViews"][doc["images"][0]["bufferView"]];image=data[v["byteOffset"]:v["byteOffset"]+v["byteLength"]]
    assert image[:8]==b"\x89PNG\r\n\x1a\n" and image[-8:-4]==b"IEND" and struct.unpack_from(">II",image,16)==(128,128)
    return {"meshes":3,"triangles":triangles,"materials":3,"embedded_textures":1,"bounds_min":lo,"bounds_max":hi,"bytes":len(raw)}
if __name__=="__main__":
    import sys
    print(json.dumps(verify(sys.argv[1]),indent=2))
