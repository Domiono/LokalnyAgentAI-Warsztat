"""Model-free extrusion of an explicit transparent PNG silhouette on a small grid."""
import base64,hashlib,json,math,re,struct,zlib
from png_alpha056 import decode
from material_jobs import png_bytes
from program_adapters import safe_path
from sketch_glb060 import CAP
from natural_chat import fold

PAT=re.compile(r"(?:wytlocz|wyekstruduj) sylwetke (?:png )?z pliku ([A-Za-z0-9_./-]{1,160}\.png) szerokosc ([0-9]{1,4}(?:[.,][0-9]{1,3})?) cm grubosc ([0-9]{1,4}(?:[.,][0-9]{1,3})?) cm")
BAD="Nie przygotowałem bryły. Wymagam przezroczystego PNG RGBA 8-bit, z czytelną sylwetką. Podaj szerokość 2–400 cm i grubość 0,2–50 cm."
HELP="Wpisz np. „Wytłocz sylwetkę z pliku znak.png szerokość 60 cm grubość 3 cm”."

def request(text):
    # Preserve case of the relative project path; fold only Polish keywords.
    m=re.fullmatch(r"(?iu)(?:wytłocz|wytlocz|wyekstruduj)\s+sylwetk[ęe]\s+(?:png\s+)?z\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.png)\s+szeroko[śs][ćc]\s+([0-9]{1,4}(?:[.,][0-9]{1,3})?)\s+cm\s+grubo[śs][ćc]\s+([0-9]{1,4}(?:[.,][0-9]{1,3})?)\s+cm[.!?]?",text.strip())
    if m:return (m[1],float(m[2].replace(",","."))/100,float(m[3].replace(",","."))/100)
    if fold(text).startswith(("wytlocz sylwetke","wyekstruduj sylwetke")):return ()
    return None

def read(w,path):
    p=safe_path(w.root,path,{".png"})
    with p.open("rb") as f:return f.read(8*1024*1024+1)

def grid(raw,width,depth):
    if not .02<=width<=4 or not .002<=depth<=.5:raise ValueError(BAD)
    w,h,ch,pix,_,counts=decode(raw)
    if ch!=4 or counts[0]==0 or counts[2]+counts[1]==0:raise ValueError(BAD)
    x0,y0,x1,y1=w,h,-1,-1
    for y in range(h):
        for x in range(w):
            if pix[(y*w+x)*4+3]>=128:x0=min(x0,x);y0=min(y0,y);x1=max(x1,x);y1=max(y1,y)
    if x1<0:raise ValueError(BAD)
    bw=x1-x0+1;bh=y1-y0+1;H=width*bh/bw
    if not .002<=H<=4:raise ValueError(BAD)
    gw=min(bw,max(1,math.floor(bw*32/max(bw,bh)+.5)));gh=min(bh,max(1,math.floor(bh*32/max(bw,bh)+.5)))
    mask=[];rgb=bytearray()
    for y in range(gh):
        sy=y0+min(bh-1,((2*y+1)*bh)//(2*gh))
        for x in range(gw):
            sx=x0+min(bw-1,((2*x+1)*bw)//(2*gw));i=4*(sy*w+sx)
            on=pix[i+3]>=128;mask.append(on);rgb.extend(pix[i:i+3] if on else b"\x00\x00\x00")
    if not any(mask):raise ValueError(BAD)
    # Diagonally touching cells would share only a vertical edge, not a closed
    # manifold at that edge. Fail rather than silently bridge or fill pixels.
    for y in range(gh-1):
        for x in range(gw-1):
            a,b,c,d=mask[y*gw+x],mask[y*gw+x+1],mask[(y+1)*gw+x],mask[(y+1)*gw+x+1]
            if a==d and b==c and a!=b:raise ValueError(BAD)
    return gw,gh,H,mask,bytes(rgb)

def build(raw,width,depth):
    w,h,H,mask,rgb=grid(raw,width,depth)
    a=width/w;b=H/h;half=depth/2
    faces=bytearray();sides=bytearray();face_count=side_count=0
    def quad(out,n,pts,uv):
        for j in (0,1,2,0,2,3):out.extend(struct.pack("<8f",*pts[j],*n,*uv[j]))
    def on(x,y):return 0<=x<w and 0<=y<h and mask[y*w+x]
    for y in range(h):
        for x in range(w):
            if not on(x,y):continue
            l=x*a-width/2;r=l+a;top=H-y*b;bot=top-b
            u0=x/w;u1=(x+1)/w;v0=y/h;v1=(y+1)/h
            quad(faces,(0,0,1),[(l,bot,half),(r,bot,half),(r,top,half),(l,top,half)],[(u0,v1),(u1,v1),(u1,v0),(u0,v0)])
            quad(faces,(0,0,-1),[(r,bot,-half),(l,bot,-half),(l,top,-half),(r,top,-half)],[(u1,v1),(u0,v1),(u0,v0),(u1,v0)])
            face_count+=4
            uv=[(0,0),(1,0),(1,1),(0,1)]
            for nx,ny,n,pts in (
                (x-1,y,(-1,0,0),[(l,bot,-half),(l,bot,half),(l,top,half),(l,top,-half)]),
                (x+1,y,(1,0,0),[(r,bot,half),(r,bot,-half),(r,top,-half),(r,top,half)]),
                (x,y-1,(0,1,0),[(l,top,half),(r,top,half),(r,top,-half),(l,top,-half)]),
                (x,y+1,(0,-1,0),[(l,bot,-half),(r,bot,-half),(r,bot,half),(l,bot,half)])):
                if not on(nx,ny):quad(sides,n,pts,uv);side_count+=2
    tex=png_bytes(w,h,rgb,3)
    # Front/back has sampled color image; sidewalls neutral solid. All embedded.
    data=bytearray();doc={"asset":{"version":"2.0","generator":"Bob silhouette grid"},"scene":0,"scenes":[{"nodes":[0]}],"nodes":[{"mesh":0,"name":"sylwetka"}],"meshes":[{"name":"sylwetka","primitives":[]}],"materials":[{"name":"obraz","pbrMetallicRoughness":{"baseColorTexture":{"index":0},"metallicFactor":0,"roughnessFactor":.75}},{"name":"boki","pbrMetallicRoughness":{"baseColorFactor":[.35,.35,.35,1],"metallicFactor":0,"roughnessFactor":.75}}],"textures":[{"source":0,"sampler":0}],"samplers":[{"magFilter":9728,"minFilter":9728,"wrapS":33071,"wrapT":33071}],"images":[],"bufferViews":[],"accessors":[]}
    def view(blob,stride=False):
        data.extend(b"\0"*((-len(data))%4));v={"buffer":0,"byteOffset":len(data),"byteLength":len(blob)}
        if stride:v.update(byteStride=32,target=34962)
        doc["bufferViews"].append(v);data.extend(blob);return len(doc["bufferViews"])-1
    doc["images"].append({"bufferView":view(tex),"mimeType":"image/png"})
    for i,blob in enumerate((faces,sides)):
        v=view(blob,True);records=list(struct.iter_unpack("<8f",blob));num=len(records);attrs={}
        for name,offset,typ in (("POSITION",0,"VEC3"),("NORMAL",12,"VEC3"),("TEXCOORD_0",24,"VEC2")):
            acc={"bufferView":v,"byteOffset":offset,"componentType":5126,"count":num,"type":typ}
            if name=="POSITION":acc.update(min=[min(t[j] for t in records) for j in range(3)],max=[max(t[j] for t in records) for j in range(3)])
            attrs[name]=len(doc["accessors"]);doc["accessors"].append(acc)
        doc["meshes"][0]["primitives"].append({"attributes":attrs,"material":i,"mode":4})
    data.extend(b"\0"*((-len(data))%4));doc["buffers"]=[{"byteLength":len(data)}]
    js=json.dumps(doc,separators=(",",":"),allow_nan=False).encode();js+=b" "*((-len(js))%4)
    total=28+len(js)+len(data)
    if total>CAP:raise ValueError(BAD)
    glb=struct.pack("<4sII",b"glTF",2,total)+struct.pack("<I4s",len(js),b"JSON")+js+struct.pack("<I4s",len(data),b"BIN\0")+data
    return glb,tex,{"w":w,"h":h,"faces":face_count+side_count,"height":H}

def answer(info):
    return f"Przygotowałem przybliżoną bryłę z maski alfa: siatka {info['w']} × {info['h']}, {info['faces']} trójkątów. Wytłoczenie płaskiej sylwetki, nie pełne odtworzenie obiektu 3D. Oryginał PNG bez zmian. Zapisz GLB poniżej."

def handle(chat,cmd):
    if not cmd:return chat.result(HELP)
    path,width,depth=cmd
    try:
        raw=read(chat.s.w,path);glb,preview,info=build(raw,width,depth)
        anchor={"kind":"silhouette_glb","project":chat.project_key(),"path":path,"source":hashlib.sha256(raw).hexdigest(),"width":width,"depth":depth}
        return chat.result(answer(info),anchor=anchor,photo_image=base64.b64encode(preview).decode())
    except (ValueError,OSError,zlib.error):return chat.result(BAD)

def export(state,data):
    if data:raise ValueError(BAD)
    chat=state.chat;a=chat.last_anchor()
    if not isinstance(a,dict) or a.get("kind")!="silhouette_glb" or a.get("project")!=chat.project_key():raise ValueError("Otwórz aktualny szkic sylwetki w tym projekcie.")
    raw=read(chat.s.w,a["path"])
    if hashlib.sha256(raw).hexdigest()!=a["source"]:raise ValueError("Źródło PNG zmieniło się. Wytłocz sylwetkę ponownie.")
    g,_,_=build(raw,a["width"],a["depth"])
    return {"name":"Bob-sylwetka.glb","data":base64.b64encode(g).decode()}
