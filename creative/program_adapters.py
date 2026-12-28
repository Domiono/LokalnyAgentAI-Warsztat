"""Read-only program/file adapters: no process launch, no script execution."""
import ast, json, os, re, stat, struct
from pathlib import Path, PurePosixPath

DENY={"node_modules","venv","__pycache__"}
SENSITIVE=("secret","credential","password","token","private_key")
def clean_part(part):
    return bool(part) and not part.startswith(".") and part.lower() not in DENY and not any(x in part.lower() for x in SENSITIVE)
def safe_path(root,rel,suffixes=None,must_exist=True):
    if not isinstance(rel,str) or not rel or len(rel)>500 or "\\" in rel or ":" in rel:
        raise ValueError("Niedozwolona ścieżka.")
    parts=rel.split("/")
    if not all(clean_part(p) for p in parts):raise ValueError("Niedozwolona ścieżka.")
    root=Path(root).resolve(strict=True); p=root
    for part in parts:
        p=p/part
        if p.is_symlink():raise ValueError("Dowiązanie niedozwolone.")
        if p.exists():
            attrs=getattr(p.lstat(),"st_file_attributes",0)
            if attrs & getattr(stat,"FILE_ATTRIBUTE_REPARSE_POINT",0x400):raise ValueError("Punkt ponownej analizy niedozwolony.")
    if not p.resolve().is_relative_to(root):raise ValueError("Ścieżka poza projektem.")
    if suffixes and p.suffix.lower() not in suffixes:raise ValueError("Nieobsługiwany typ.")
    if must_exist and not p.is_file():raise FileNotFoundError(rel)
    return p
def read_text(p,limit=200_000):
    if p.stat().st_size>limit:raise ValueError("Plik zbyt duży do analizy.")
    return p.read_text(encoding="utf-8")
def scan(root,limit=1000):
    root=Path(root).resolve(strict=True); found=[]
    for base,dirs,files in os.walk(root,followlinks=False):
        clean=[]
        for d in dirs:
            try:
                rel=(Path(base)/d).relative_to(root).as_posix()
                safe_path(root,rel,must_exist=False)
                clean.append(d)
            except (ValueError,OSError):pass
        dirs[:]=clean
        for name in sorted(files):
            rel=(Path(base)/name).relative_to(root).as_posix()
            try:safe_path(root,rel)
            except (ValueError,OSError):continue
            found.append(rel)
            if len(found)>=limit:return found,True
    return found,False
def resource_status(root,ref):
    if ref.startswith("uid://"):return {"path":ref,"status":"uid_requires_engine"}
    if not ref.startswith("res://"):return {"path":ref,"status":"non_project_reference"}
    rel=ref[6:]
    try:
        p=safe_path(root,rel,must_exist=False)
        return {"path":ref,"status":"exists" if p.is_file() else "missing"}
    except (ValueError,OSError):return {"path":ref,"status":"excluded_or_invalid"}
def godot_project(root):
    p=safe_path(root,"project.godot",{".godot"})
    content=read_text(p);section=""; cfg={};autoload=[]
    for line in content.splitlines():
        line=line.strip()
        if not line or line.startswith((";","#")):continue
        if line.startswith("[") and line.endswith("]"):section=line[1:-1];continue
        if "=" not in line:continue
        k,v=line.split("=",1);key=(section,k.strip());v=v.strip().strip('"')
        if section=="autoload":
            autoload.append({"name":k.strip(),"reference":resource_status(root,v.lstrip("*"))})
        elif key in {("","config_version"),("application","config/name"),("application","run/main_scene"),("rendering","renderer/rendering_method"),("rendering","renderer/rendering_method.mobile")}:
            cfg["/".join(x for x in key if x)]=v
    files,limited=scan(root)
    counts={}
    for rel in files:
        ext=Path(rel).suffix.lower()
        if ext in {".gd",".tscn",".tres",".cs",".glb",".gltf",".blend",".png",".jpg",".webp"}:counts[ext]=counts.get(ext,0)+1
    main=cfg.get("application/run/main_scene")
    return {"tool":"godot_static","settings":cfg,"main_scene":resource_status(root,main) if main else {"status":"not_declared"},"autoload":autoload[:50],"asset_counts":counts,"scan_limited":limited,"note":"Odczyt statyczny; silnika nie uruchomiono, UID i zachowanie gry wymagają testu w Godocie."}
def godot_scene(root,path):
    source=read_text(safe_path(root,path,{".tscn",".tres"}))
    refs=[]
    for line in source.splitlines():
        if line.strip().startswith("[ext_resource"):
            m=re.search(r'\bpath="([^"]+)"',line)
            if m:refs.append(resource_status(root,m.group(1)))
        if len(refs)>=100:break
    return {"tool":"godot_scene_static","path":path,"node_declarations":sum(line.strip().startswith("[node ") for line in source.splitlines()),"external_resources":refs,"missing":sum(x["status"]=="missing" for x in refs),"note":"Nie uruchamiano sceny; to tylko jawne odwołania tekstowe."}
def inspect_glb(root,rel):
    path=safe_path(root,rel,{".glb"})
    length=path.stat().st_size
    with path.open("rb") as f:
        header=f.read(12)
        if len(header)!=12:raise ValueError("Niekompletny nagłówek GLB.")
        magic,version,declared=struct.unpack("<4sII",header)
        if magic!=b"glTF" or version!=2 or declared!=length:raise ValueError("Niezgodny nagłówek GLB 2.0.")
        chunk=f.read(8)
        if len(chunk)!=8:raise ValueError("Brak pierwszego fragmentu.")
        chunklen,kind=struct.unpack("<I4s",chunk)
        if kind!=b"JSON" or chunklen>2_000_000 or 20+chunklen>length or chunklen%4:raise ValueError("Brak obsługiwanego fragmentu JSON.")
        document=json.loads(f.read(chunklen).decode("utf-8").rstrip(" \t\r\n\0"))
    if not isinstance(document,dict):raise ValueError("Nieprawidłowy JSON glTF.")
    accessors=document.get("accessors",[]);meshes=document.get("meshes",[])
    counts={"primitives":0,"vertices_referenced":0,"triangle_count_estimate":0,"non_triangular_primitives":0};warnings=[];mins=[];maxs=[]
    def accessor(index):
        if not isinstance(index,int) or index<0 or index>=len(accessors):warnings.append("Nieprawidłowy indeks accessora.");return {}
        return accessors[index] if isinstance(accessors[index],dict) else {}
    for mesh in meshes[:10000]:
        for primitive in mesh.get("primitives",[])[:1000]:
            counts["primitives"]+=1
            if counts["primitives"]>100000:raise ValueError("Za dużo prymitywów.")
            pos=accessor(primitive.get("attributes",{}).get("POSITION"))
            vc=pos.get("count",0)
            if not isinstance(vc,int) or vc<0:vc=0;warnings.append("Nieprawidłowa liczba wierzchołków.")
            counts["vertices_referenced"]+=vc
            a=accessor(primitive["indices"]) if "indices" in primitive else pos
            n=a.get("count",0);n=n if isinstance(n,int) and n>=0 else 0
            mode=primitive.get("mode",4)
            if mode==4:counts["triangle_count_estimate"]+=n//3
            elif mode in (5,6):counts["triangle_count_estimate"]+=max(0,n-2)
            else:counts["non_triangular_primitives"]+=1
            lo,hi=pos.get("min"),pos.get("max")
            if isinstance(lo,list) and isinstance(hi,list) and len(lo)==len(hi)==3 and all(isinstance(v,(int,float)) for v in lo+hi):mins.append(lo);maxs.append(hi)
    external=[]
    for category in ("buffers","images"):
        for v in document.get(category,[])[:100]:
            uri=v.get("uri") if isinstance(v,dict) else None
            if isinstance(uri,str) and not uri.startswith("data:"):external.append({"kind":category,"uri":uri[:300]})
    if external:warnings.append("Zewnętrzne URI nie zostały pobrane.")
    if len(meshes)>10000:warnings.append("Ograniczono liczbę analizowanych siatek.")
    return {"tool":"glb_metadata","path":rel,"file_bytes":length,"meshes":len(meshes),"nodes":len(document.get("nodes",[])),"materials":len(document.get("materials",[])),"textures":len(document.get("textures",[])),"skins":len(document.get("skins",[])),"animations":len(document.get("animations",[])),**counts,"local_bounds":None if not mins else {"min":[min(v[i] for v in mins) for i in range(3)],"max":[max(v[i] for v in maxs) for i in range(3)]},"external_references":external[:25],"warnings":list(dict.fromkeys(warnings))[:20],"note":"Liczby z metadanych JSON, nie weryfikacja rzeczywistej topologii ani renderu; bounds lokalne, bez transformacji sceny."}
def inspect_blend(root,rel):
    p=safe_path(root,rel,{".blend"})
    with p.open("rb") as f:h=f.read(12)
    if h[:7]!=b"BLENDER" or len(h)<12:return {"tool":"blend_header","status":"unknown_or_compressed","note":"Do analizy kształtu wyeksportuj GLB. Blendera nie uruchomiono."}
    return {"tool":"blend_header","file_bytes":p.stat().st_size,"version":h[9:12].decode("ascii",errors="replace"),"pointer_bytes":8 if h[7:8]==b"-" else 4 if h[7:8]==b"_" else None,"note":"Tylko nagłówek pliku, bez uruchamiania Blendera."}
def check_syntax(root,rel):
    p=safe_path(root,rel,{".py",".json"});s=read_text(p)
    try:
        if p.suffix==".py":ast.parse(s)
        else:json.loads(s)
        return {"path":rel,"syntax":"ok","executed":False}
    except (SyntaxError,json.JSONDecodeError) as e:
        return {"path":rel,"syntax":"error","line":getattr(e,"lineno",None),"message":str(e)[:300],"executed":False}
