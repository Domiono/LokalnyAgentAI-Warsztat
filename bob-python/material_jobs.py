"""Standalone deterministic tileable PBR texture generator, Python stdlib only.

Recipes are data, no model code or network. A one-pixel duplicated seam is
intentional: exact seam equality for exported PNGs and wrapped normal gradients.
"""
import json,math,struct,zlib,secrets,re,os,tempfile
from pathlib import Path
from array import array
from surface_detail059 import KINDS as TYPES, SurfaceDetail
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
    """Feed zero-filter scanlines to zlib, retaining only one compressed payload."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind+data))

    stride = w*channels
    result = bytearray(b"\x89PNG\r\n\x1a\n")
    result.extend(chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2 if channels == 3 else 0, 0, 0, 0)))
    position = len(result)
    result.extend(b"\0\0\0\0IDAT")
    codec = zlib.compressobj(6)
    with memoryview(raw) as rows:
        for i in range(0, len(raw), stride):
            result.extend(codec.compress(b"\x00"+rows[i:i+stride]))
    result.extend(codec.flush())
    struct.pack_into(">I", result, position, len(result)-position-8)
    with memoryview(result)[position+4:] as packed:
        checksum = zlib.crc32(packed)
    result.extend(struct.pack(">I", checksum))
    result.extend(chunk(b"IEND", b""))
    return bytes(result)


def png(path,w,h,raw,channels):
    Path(path).write_bytes(png_bytes(w,h,raw,channels))


def _normal_row(out, n, y, previous, current, following):
    # The first and last samples on each work row are wrapped neighbours.
    dst = y*n*3
    for x in range(1, n):
        dx = (current[x+1]-current[x-1])*2.4
        dy = (following[x]-previous[x])*2.4
        mag = math.sqrt(dx*dx+dy*dy+1)
        out[dst] = int((.5-.5*dx/mag)*255+.5)
        out[dst+1] = int((.5+.5*dy/mag)*255+.5)
        out[dst+2] = int((.5+.5/mag)*255+.5)
        dst += 3


def generate_maps(recipe):
    """Keep five float rows at most. Only final byte maps occupy the full image."""
    r = validate(recipe)
    n = r["resolution"]
    period = n-1
    red, green, blue = r["color"]
    detail = SurfaceDetail(r["kind"], n, int(r["scale"]+.5), r["seed"], r["roughness"])
    color, normal = bytearray(n*n*3), bytearray(n*n*3)
    roughmap, heightmap = bytearray(n*n), bytearray(n*n)
    first = second = previous = current = None
    for y in range(period):
        following = array("f", [0])*(n+1)
        offset = y*n
        for x in range(period):
            h, t, rr = detail.sample(x, y)
            i = offset+x
            following[x+1] = 0 if h < 0 else 1 if h > 1 else h
            tone = 0 if t < 0 else 1.3 if t > 1.3 else t
            a, b, c = red*tone, green*tone, blue*tone
            pixel = i*3
            color[pixel] = 255 if a >= 1 else int(a*255+.5)
            color[pixel+1] = 255 if b >= 1 else int(b*255+.5)
            color[pixel+2] = 255 if c >= 1 else int(c*255+.5)
            roughmap[i] = 0 if rr <= 0 else 255 if rr >= 1 else int(rr*255+.5)
            heightmap[i] = int(following[x+1]*255+.5)
        following[0], following[-1] = following[-2], following[1]
        if y == 0:
            first = following
        elif y == 1:
            second = following
        else:
            _normal_row(normal, n, y-1, previous, current, following)
        previous, current = current, following
    # Compute the two rows that need a neighbour across the tile boundary.
    _normal_row(normal, n, 0, current, first, second)
    _normal_row(normal, n, period-1, previous, current, first)
    # Copy edge explicitly to handle floating-point coordinate boundaries exactly.
    def edges(buf,channels):
        stride=n*channels
        for y in range(n):buf[y*stride+stride-channels:y*stride+stride]=buf[y*stride:y*stride+channels]
        buf[(n-1)*stride:n*stride]=buf[:stride]
    maps = {"basecolor.png": (color, 3), "normal.png": (normal, 3),
            "roughness.png": (roughmap, 1), "height.png": (heightmap, 1)}
    for buf, channels in maps.values():
        edges(buf, channels)
    return maps


def _write_checked(path, data):
    with path.open("xb") as stream:
        if stream.write(data) != len(data):
            raise OSError("Niepełny zapis materiału.")
        stream.flush()
        os.fsync(stream.fileno())
    original = memoryview(data)
    with path.open("rb") as stream:
        for start in range(0, len(data), 65536):
            if stream.read(65536) != original[start:start+65536]:
                raise OSError("Zapisane dane materiału są niezgodne.")
        if stream.read(1):
            raise OSError("Nadmiarowe dane w zapisie materiału.")


def generate(recipe, out):
    """Expose the directory only after all four maps and the report read back."""
    r = validate(recipe)
    out = Path(out)
    if out.exists() or out.is_symlink():
        raise ValueError("Wynikowy katalog już istnieje.")
    out.parent.mkdir(parents=True, exist_ok=True)
    n = r["resolution"]
    maps = generate_maps(r)
    report = {
        "recipe": r,
        "generator": "periodic-059",
        "maps": list(maps),
        "edge_continuity": "exact duplicated boundary on all 4 maps",
        "note": ("Proceduralne materiały, nie fotografie. Basecolor sRGB. "
                 "Normal, roughness i height to dane liniowe. Normal tangent OpenGL +Y."),
    }
    with tempfile.TemporaryDirectory(prefix=".pbr-", dir=out.parent) as scratch:
        stage = Path(scratch) / "maps"
        stage.mkdir()
        for name, (buf, channels) in maps.items():
            stride = n*channels
            if (buf[:stride] != buf[-stride:] or any(
                    buf[y*stride:y*stride+channels] != buf[(y+1)*stride-channels:(y+1)*stride]
                    for y in range(n))):
                raise ValueError("Niezgodne brzegi mapy materiału.")
            _write_checked(stage / name, png_bytes(n, n, buf, channels))
        _write_checked(stage / "report.json", json.dumps(report, indent=2, ensure_ascii=False).encode("utf-8"))
        if out.exists() or out.is_symlink():
            raise ValueError("Wynikowy katalog już istnieje.")
        stage.rename(out)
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
    def __init__(self,root,*,before_compute=None):self.root=Path(root).resolve();self.before_compute=before_compute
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
        job=self._job(jid);recipe=validate(json.loads((job/"material.json").read_text(encoding="utf-8")))
        if (job/"output").exists() or (job/"output").is_symlink():raise ValueError("Wynikowy katalog już istnieje.")
        if self.before_compute is not None:
            from heavy_local068 import large_material
            if large_material(recipe["resolution"]):self.before_compute()
        report=generate(recipe,job/"output");report["directory"]=str(job/"output")
        return report
    def from_photo(self,source,resolution,roughness,strength):
        from material_photo import generate_from_image
        self.root.mkdir(parents=True,exist_ok=True)
        jid=secrets.token_hex(12);job=self.root/jid;job.mkdir()
        # The file path is supplied by the user; no automatic reads of other files.
        report=generate_from_image(source,job/"output",resolution,roughness,strength,before_compute=self.before_compute)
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
