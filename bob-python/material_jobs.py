"""Standalone deterministic tileable PBR texture generator, Python stdlib only.

Recipes are data, no model code or network. A one-pixel duplicated seam is
intentional: exact seam equality for exported PNGs and wrapped normal gradients.
"""
import json,math,random,struct,zlib,secrets,re
from pathlib import Path
from array import array
TYPES=("asphalt","brick","concrete","wood","stone","metal","fabric","sand")
PRESETS={"asphalt":([.19,.20,.21],.9),"brick":([.57,.23,.13],.85),"concrete":([.48,.46,.43],.82),"wood":([.49,.27,.12],.72),"stone":([.39,.42,.42],.87),"metal":([.32,.34,.36],.45),"fabric":([.21,.32,.40],.9),"sand":([.72,.60,.38],.95)}
def clamp(v,a=0,b=1):return max(a,min(b,v))
def validate(v):
    if not isinstance(v,dict) or set(v)!={"kind","color","roughness","scale","seed","resolution"}:raise ValueError("Nieprawidłowa recepta materiału.")
    k=v["kind"];c=v["color"];r=v["roughness"];s=v["scale"]
    if k not in TYPES or not isinstance(c,list) or len(c)!=3 or not all(type(x) in (float,int) and math.isfinite(x) and 0<=x<=1 for x in c):raise ValueError("Nieprawidłowy materiał lub kolor.")
    if type(r) not in (int,float) or not .1<=r<=1 or type(s) not in (int,float) or not 1<=s<=8:raise ValueError("Nieprawidłowa szorstkość lub skala.")
    if type(v["resolution"]) is not int or v["resolution"] not in (256,512,1024) or type(v["seed"]) is not int or not 0<=v["seed"]<=2**31-1:raise ValueError("Nieprawidłowa rozdzielczość/ziarno.")
    return {**v,"color":[float(x) for x in c],"roughness":float(r),"scale":float(s)}
def preset(kind,resolution=512,seed=1234):
    color,r=PRESETS[kind]
    return validate({"kind":kind,"color":list(color),"roughness":r,"scale":3,"seed":seed,"resolution":resolution})
def png_bytes(w,h,raw,channels):
    def chunk(t,x):return struct.pack(">I",len(x))+t+x+struct.pack(">I",zlib.crc32(t+x)&0xffffffff)
    stride=w*channels
    content=b"".join(b"\x00"+raw[i:i+stride] for i in range(0,len(raw),stride))
    blob=b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">IIBBBBB",w,h,8,2 if channels==3 else 0,0,0,0))+chunk(b"IDAT",zlib.compress(content,6))+chunk(b"IEND",b"")
    return blob

def png(path,w,h,raw,channels):
    Path(path).write_bytes(png_bytes(w,h,raw,channels))
class PeriodicNoise:
    def __init__(self,grid,seed,n):
        self.g=grid;self.n=n;r=random.Random(seed);self.v=[r.random() for _ in range(grid*grid)]
        self.coords=[]
        for i in range(n):
            t=i*grid/(n-1);j=int(t);f=t-j;self.coords.append((j%grid,(j+1)%grid,f*f*(3-2*f)))
    def at(self,x,y):
        a,b,u=self.coords[x];c,d,v=self.coords[y];g=self.g;t=self.v
        return (t[c*g+a]*(1-u)+t[c*g+b]*u)*(1-v)+(t[d*g+a]*(1-u)+t[d*g+b]*u)*v

def generate(recipe,out):
    r=validate(recipe);out=Path(out)
    if out.exists():raise ValueError("Wynikowy katalog już istnieje.")
    out.mkdir(parents=True)
    n=r["resolution"];k=r["kind"];seed=r["seed"];scale=round(r["scale"]);base=r["color"]
    noise=[PeriodicNoise(g,seed+i*7919,n) for i,g in enumerate((max(2,scale*2),max(4,scale*8),max(16,scale*32)))]
    fine_rng=random.Random(seed+92731)
    height=array("f",[0])* (n*n);tone=array("f",[0])*(n*n);rough=array("f",[0])*(n*n)
    for y in range(n):
        v=y/(n-1)
        for x in range(n):
            u=x/(n-1);a,b,c=[q.at(x,y) for q in noise];f=.5*a+.3*b+.2*c
            if k=="brick":
                rows=scale*4;cols=scale*2;ry=(v*rows)%1;row=int(v*rows)%rows;rx=(u*cols+(row%2)*.5)%1
                mortar=min(ry,1-ry,rx,1-rx);j=clamp(mortar*24)
                h=.17+.66*j+.08*f;t=.37+.63*j+.15*(a-.5);rr=.88-.13*j
            elif k=="wood":
                grain=math.sin(2*math.pi*(v*scale*12+.15*math.sin(2*math.pi*u*2)+.18*b));h=.5+.09*grain+.08*c;t=.96+.14*grain+.18*(a-.5);rr=r["roughness"]+.07*(grain)
            elif k=="metal":
                grain=math.sin(2*math.pi*v*scale*32);h=.5+.04*grain+.04*c;t=.93+.09*grain+.1*(a-.5);rr=r["roughness"]+.08*(b-.5)
            elif k=="fabric":
                weave=math.sin(2*math.pi*u*scale*40)*math.sin(2*math.pi*v*scale*40);h=.5+.2*weave+.06*c;t=.9+.16*weave+.1*(a-.5);rr=.92
            elif k=="asphalt":
                fine=fine_rng.random();gran=clamp((c-.35)*1.6);pebble=clamp(.65*gran+.35*fine)
                h=.26+.33*pebble+.12*b;t=.70+.44*pebble+.17*a+.18*(fine-.5);rr=.88+.08*(f-.5)
            elif k=="sand":
                h=.36+.3*c+.12*b;t=.85+.25*c+.16*a;rr=.94
            elif k=="concrete":
                h=.45+.16*b+.09*c;t=.82+.29*a+.2*c;rr=r["roughness"]+.1*(b-.5)
            else:
                h=.16+.64*f;t=.69+.52*f;rr=r["roughness"]+.14*(c-.5)
            i=y*n+x;height[i]=clamp(h);tone[i]=clamp(t,0,1.3);rough[i]=clamp(rr)
    color=bytearray(n*n*3);normal=bytearray(n*n*3);roughmap=bytearray(n*n);heightmap=bytearray(n*n)
    period=n-1
    for y in range(n):
        for x in range(n):
            i=y*n+x;idx=i*3
            # Explicit duplicated edges; use periodic neighbors, not clamping.
            xx=x%period;yy=y%period
            dx=(height[yy*n+(xx+1)%period]-height[yy*n+(xx-1)%period])*2.4
            dy=(height[((yy+1)%period)*n+xx]-height[((yy-1)%period)*n+xx])*2.4
            mag=math.sqrt(dx*dx+dy*dy+1)
            for j in range(3):color[idx+j]=round(clamp(base[j]*tone[i])*255)
            normal[idx:idx+3]=bytes([round((.5-.5*dx/mag)*255),round((.5+.5*dy/mag)*255),round((.5+.5/mag)*255)])
            roughmap[i]=round(rough[i]*255);heightmap[i]=round(height[i]*255)
    # Copy edge explicitly to handle floating-point coordinate boundaries exactly.
    def edges(buf,channels):
        stride=n*channels
        for y in range(n):buf[y*stride+stride-channels:y*stride+stride]=buf[y*stride:y*stride+channels]
        buf[(n-1)*stride:n*stride]=buf[:stride]
    for name,b,channels in (("basecolor.png",color,3),("normal.png",normal,3),("roughness.png",roughmap,1),("height.png",heightmap,1)):
        edges(b,channels);png(out/name,n,n,bytes(b),channels)
        assert all(b[(y*n)*channels:(y*n+1)*channels]==b[(y*n+n-1)*channels:(y*n+n)*channels] for y in range(n))
        assert b[:n*channels]==b[(n-1)*n*channels:]
    report={"recipe":r,"maps":["basecolor.png","normal.png","roughness.png","height.png"],"edge_continuity":"exact duplicated boundary on all 4 maps","note":"Proceduralne materiały, nie fotografie. Basecolor sRGB; normal/roughness/height w danych liniowych. Normal tangent OpenGL +Y."}
    (out/"report.json").write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding="utf-8")
    return report

def material_schema():
    props={"kind":{"type":"string","enum":list(TYPES)},"color":{"type":"array","items":{"type":"number","minimum":0,"maximum":1},"minItems":3,"maxItems":3},"roughness":{"type":"number","minimum":.1,"maximum":1},"scale":{"type":"number","minimum":1,"maximum":8}}
    return {"type":"object","properties":props,"required":list(props),"additionalProperties":False}
def plan_model(model,task,resolution,seed):
    import os
    from agent import request_json
    if not isinstance(task,str) or not 3<=len(task)<=1200:raise ValueError("Opisz materiał (3–1200 znaków).")
    # Keep the text model's job compact. It proposes a preset, not executable code.
    prompt="Dobierz parametry tekstury do gry. Wybierz typ asphalt/asfalt, brick/cegła, concrete/beton, wood/drewno, stone/kamień, metal, fabric/tkanina, sand/piasek. Kolor sRGB 0–1, roughness 0.1–1, scale 1–8 (więcej drobnych detali). Zwróć dokładnie JSON schematu. Nie generuj kodu."
    key=os.environ.get("LOCAL_AGENT_API_KEY");headers={"Authorization":"Bearer "+key} if key else None
    r=request_json(model.url,{"model":model.model,"messages":[{"role":"system","content":prompt},{"role":"user","content":task}],"temperature":.1,"max_tokens":150,"response_format":{"type":"json_object","schema":material_schema()}},headers=headers,timeout=120)
    value=json.loads(r["choices"][0]["message"]["content"])
    if not isinstance(value,dict) or set(value)!=set(material_schema()["properties"]):raise ValueError("Nieprawidłowa odpowiedź modelu.")
    return validate({**value,"resolution":resolution,"seed":seed})
class MaterialJobs:
    def __init__(self,root):self.root=Path(root).resolve()
    def prepare(self,recipe):
        validated=validate(recipe);self.root.mkdir(parents=True,exist_ok=True)
        jid=secrets.token_hex(12);job=self.root/jid;job.mkdir()
        (job/"material.json").write_text(json.dumps(validated,ensure_ascii=False,indent=2),encoding="utf-8")
        return {"job_id":jid,"recipe":validated,"directory":str(job)}
    def _job(self,jid):
        if not isinstance(jid,str) or not re.fullmatch(r"[a-f0-9]{24}",jid):raise ValueError("Nieprawidłowy identyfikator.")
        job=self.root/jid
        if not job.is_dir() or job.is_symlink() or not (job/"material.json").is_file() or (job/"material.json").is_symlink():raise ValueError("Zadanie niedostępne.")
        return job
    def render(self,jid):
        job=self._job(jid);recipe=json.loads((job/"material.json").read_text(encoding="utf-8"))
        report=generate(recipe,job/"output");report["directory"]=str(job/"output")
        return report
    def from_photo(self,source,resolution,roughness,strength):
        from material_photo import generate_from_image
        self.root.mkdir(parents=True,exist_ok=True)
        jid=secrets.token_hex(12);job=self.root/jid;job.mkdir()
        # The file path is supplied by the user; no automatic reads of other files.
        report=generate_from_image(source,job/"output",resolution,roughness,strength)
        (job/"material.json").write_text(json.dumps({"kind":"photo_derived","source_sha256":report["source_sha256"]}),encoding="utf-8")
        report["directory"]=str(job/"output");report["job_id"]=jid
        return report
    def preview(self,jid,name):
        if name not in ("basecolor.png","normal.png","roughness.png","height.png"):raise ValueError("Nieprawidłowa mapa.")
        p=self._job(jid)/"output"/name
        if not p.is_file() or p.is_symlink() or p.stat().st_size>5*1024*1024:raise ValueError("Mapa niedostępna.")
        raw=p.read_bytes()
        if raw[:8]!=b"\x89PNG\r\n\x1a\n":raise ValueError("Nieprawidłowy PNG.")
        return raw
