"""Export the actual bounded sketch polygons as portable GLB; no engine/network."""
import base64,json,math,struct
from creative_recipe import validate_recipe
from sketch_renderer059 import _rotation,_faces,_dot,_tones,_PERIOD,_TILE
from material_jobs import png_bytes
from local_blender059 import current
from sketch_preview059 import recent

CAP=4*1024*1024
def y_up(p):return (p[0],p[2],-p[1])
def cross(a,b):return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def srgb(v):
    v=max(0.,min(v,1.))
    return max(0,min(255,int((12.92*v if v<=.0031308 else 1.055*v**(1/2.4)-.055)*255+.5)))
def texture(m):
    raw=bytearray()
    for t in _tones(m["texture"]):
        raw.extend(srgb(v*(t/128)) for v in m["color"])
    return png_bytes(_TILE,_TILE,raw,3)
def build(source):
    r=validate_recipe(source);data=bytearray()
    doc={"asset":{"version":"2.0","generator":"Bob local sketch"},"scene":0,"scenes":[{"nodes":[]}],"nodes":[],"meshes":[],"materials":[],"buffers":[],"bufferViews":[],"accessors":[]}
    def view(blob,stride=None):
        data.extend(b"\0"*((-len(data))%4));off=len(data);data.extend(blob)
        info={"buffer":0,"byteOffset":off,"byteLength":len(blob)}
        if stride:info.update(byteStride=stride,target=34962)
        doc["bufferViews"].append(info);return len(doc["bufferViews"])-1
    def accessor(v,count,offset,typ,bounds=None):
        a={"bufferView":v,"byteOffset":offset,"componentType":5126,"count":count,"type":typ}
        if bounds:a.update(min=bounds[0],max=bounds[1])
        doc["accessors"].append(a);return len(doc["accessors"])-1
    mids={}
    for m in r["materials"]:
        mids[m["id"]]=len(doc["materials"])
        pbr={"baseColorFactor":[*m["color"],1],"metallicFactor":m["metallic"],"roughnessFactor":m["roughness"]}
        if m["texture"]!="solid":
            images=doc.setdefault("images",[]);textures=doc.setdefault("textures",[])
            images.append({"bufferView":view(texture(m)),"mimeType":"image/png"})
            textures.append({"source":len(images)-1})
            pbr["baseColorFactor"]=[1,1,1,1];pbr["baseColorTexture"]={"index":len(textures)-1}
        doc["materials"].append({"name":m["id"],"pbrMetallicRoughness":pbr})
    for i,p in enumerate(r["parts"]):
        phase=p.get("uv_phase_index",i)
        mat=r["materials"][mids[p["material"]]]
        period=_PERIOD[mat["texture"]];half=[x*.5 for x in p["size"]];rot=_rotation(p["rotation"])
        payload=bytearray();low=[math.inf]*3;high=[-math.inf]*3;count=0
        for n,face in _faces(p["shape"],half,p["bevel"]):
            k=max(range(3),key=lambda j:abs(n[j]));u=1 if k==0 else 0;v=1 if k==2 else 2
            if half[u]<half[v]:u,v=v,u
            flip=(1 if (u+1)%3==v else -1)*(1 if n[k]>0 else -1)
            world_n=y_up(tuple(_dot(row,n) for row in rot))
            for z in range(1,len(face)-1):
                tri=[face[0],face[z],face[z+1]]
                area=_dot(cross(sub(tri[1],tri[0]),sub(tri[2],tri[0])),n)
                if abs(area)<1e-12:continue
                if area<0:tri[1],tri[2]=tri[2],tri[1]
                for point in tri:
                    px=y_up(tuple(_dot(row,point)+c for row,c in zip(rot,p["position"])))
                    # Bounds must match the actual stored float32 values.
                    f=struct.unpack("<3f",struct.pack("<3f",*px))
                    for j in range(3):low[j]=min(low[j],f[j]);high[j]=max(high[j],f[j])
                    uv=(point[u]/period[0]+phase*.382,flip*point[v]/period[1]+phase*.618)
                    payload.extend(struct.pack("<8f",*f,*world_n,*uv));count+=1
        if not count:raise ValueError("Brak trójkątów szkicu.")
        b=view(payload,32);attrs={"POSITION":accessor(b,count,0,"VEC3",(low,high)),"NORMAL":accessor(b,count,12,"VEC3"),"TEXCOORD_0":accessor(b,count,24,"VEC2")}
        doc["meshes"].append({"name":p["name"],"primitives":[{"attributes":attrs,"material":mids[p["material"]],"mode":4}]})
        doc["nodes"].append({"name":p["name"],"mesh":i});doc["scenes"][0]["nodes"].append(i)
    data.extend(b"\0"*((-len(data))%4));doc["buffers"]=[{"byteLength":len(data)}]
    js=json.dumps(doc,ensure_ascii=True,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4)
    total=28+len(js)+len(data)
    if total>CAP:raise ValueError("Szkic przekracza limit eksportu GLB.")
    return struct.pack("<4sII",b"glTF",2,total)+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(data),b"BIN\0")+data

def export(state,data):
    if set(data)!={"job_id"}:raise ValueError("Nieprawidłowe żądanie eksportu.")
    for anchor in recent(state.chat.db):
        draft=current(state.chat,anchor)
        if draft and draft["job_id"]==data["job_id"] and not draft.get("pbr"):
            glb=build(draft["recipe"])
            return {"name":"Bob-szkic.glb","data":base64.b64encode(glb).decode()}
    raise ValueError("Nie potwierdziłem tej lokalnej recepty. Otwórz aktualny szkic.")
