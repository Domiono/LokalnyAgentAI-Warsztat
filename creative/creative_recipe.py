"""Constrained declarative 3D recipe and trusted Blender job planner.
No model-provided code, paths, shell commands, or arbitrary imports.
"""
import json, math, re, secrets, subprocess, os, sys
from pathlib import Path
from program_adapters import inspect_glb

MAX_PARTS=40
SHAPES=("box","cylinder","sphere","cone","torus")
TEXTURES=("solid","wood","stone","metal","fabric")
ID=re.compile(r"[A-Za-z0-9_-]{1,36}\Z")
def vec(value,n,lo,hi,label):
    if not isinstance(value,list) or len(value)!=n or any(type(x) not in (int,float) or not math.isfinite(x) or not lo<=x<=hi for x in value):raise ValueError("Nieprawidłowe "+label)
    return [float(x) for x in value]
def num(value,lo,hi,label):
    return vec([value],1,lo,hi,label)[0]
def validate_recipe(value):
    if not isinstance(value,dict) or set(value)!={"name","materials","parts"}:raise ValueError("Recepta wymaga name, materials, parts.")
    if not isinstance(value["name"],str) or not ID.fullmatch(value["name"]):raise ValueError("Nieprawidłowa nazwa zasobu.")
    if not isinstance(value["materials"],list) or not 1<=len(value["materials"])<=8:raise ValueError("Maksymalnie 8 materiałów.")
    if not isinstance(value["parts"],list) or not 1<=len(value["parts"])<=MAX_PARTS:raise ValueError("Maksymalnie 40 części.")
    mats=[];ids=set()
    for m in value["materials"]:
        if not isinstance(m,dict) or set(m)!={"id","color","roughness","metallic","texture"}:raise ValueError("Nieprawidłowy materiał.")
        name=m["id"]
        if not isinstance(name,str) or not ID.fullmatch(name) or name in ids:raise ValueError("Nieprawidłowy identyfikator materiału.")
        if m["texture"] not in TEXTURES:raise ValueError("Nieznany typ tekstury.")
        ids.add(name);mats.append({"id":name,"color":vec(m["color"],3,0,1,"kolor"),"roughness":num(m["roughness"],0.05,1,"roughness"),"metallic":num(m["metallic"],0,1,"metallic"),"texture":m["texture"]})
    parts=[];names=set()
    for p in value["parts"]:
        if not isinstance(p,dict) or set(p)!={"name","shape","position","size","rotation","material","bevel"}:raise ValueError("Nieprawidłowa część.")
        name=p["name"]
        if not isinstance(name,str) or not ID.fullmatch(name) or name in names:raise ValueError("Powtórzona lub niedozwolona nazwa części.")
        if p["shape"] not in SHAPES or p["material"] not in ids:raise ValueError("Nieznany kształt lub materiał.")
        size=vec(p["size"],3,0.015,20,"wymiary")
        bevel=num(p["bevel"],0,min(0.2,min(size)*0.45),"fazowanie")
        names.add(name);parts.append({"name":name,"shape":p["shape"],"position":vec(p["position"],3,-20,20,"pozycja"),"size":size,"rotation":vec(p["rotation"],3,-180,180,"obrót"),"material":p["material"],"bevel":bevel})
    if not parts or not all(any(p["material"]==m["id"] for p in parts) for m in mats):raise ValueError("Każdy materiał musi być użyty.")
    return {"name":value["name"],"materials":mats,"parts":parts}
def schema():
    def v3(lo,hi):return {"type":"array","items":{"type":"number","minimum":lo,"maximum":hi},"minItems":3,"maxItems":3}
    def obj(props):return {"type":"object","properties":props,"required":list(props),"additionalProperties":False}
    st={"type":"string"}
    return obj({"name":st,"materials":{"type":"array","minItems":1,"maxItems":8,"items":obj({"id":st,"color":v3(0,1),"roughness":{"type":"number"},"metallic":{"type":"number"},"texture":{"type":"string","enum":list(TEXTURES)}})},"parts":{"type":"array","minItems":1,"maxItems":10,"items":obj({"name":st,"shape":{"type":"string","enum":list(SHAPES)},"position":v3(-20,20),"size":v3(.015,20),"rotation":v3(-180,180),"material":st,"bevel":{"type":"number","minimum":0,"maximum":.2}})}})
PROMPT="""Jesteś projektantem prostych cywilnych rekwizytów 3D do gry. Wygeneruj JEDEN JSON według schematu. Skala w metrach, Z w górę, position to środek elementu, size to pełne wymiary XYZ, rotation to stopnie wokół XYZ. Użyj 4–8 dobrze spasowanych brył (maksymalnie 10), nie abstrakcyjnych kształtów. Wypełnij wszystkie pola. Nazwy ASCII bez spacji. Kolory RGB 0–1, roughness 0.05–1, metallic 0–1, bevel 0 lub bardzo mały (0.003–0.01 m) i mniejszy niż 30% najmniejszego wymiaru części. Każdy materiał musi być użyty. Nie twórz kodu ani ścieżek. Wymiary realistyczne; obiekt stoi na ziemi. To ograniczony generator rekwizytów, nie generator fotorealistycznych ludzi."""
def normalize_model_recipe(value):
    """Only cap physically impossible positive bevels. Strict validation follows."""
    if isinstance(value,dict) and isinstance(value.get("parts"),list):
        for p in value["parts"]:
            if not isinstance(p,dict):continue
            dims=p.get("size");b=p.get("bevel")
            if isinstance(dims,list) and len(dims)==3 and all(type(x) in (float,int) and math.isfinite(x) and .015<=x<=20 for x in dims) and type(b) in (float,int) and math.isfinite(b) and b>=0:
                p["bevel"]=min(b,.2,min(dims)*.30)
    return validate_recipe(value)
def model_recipe(model,task,error=""):
    from agent import request_json
    from creative_templates import template_schema,expand
    if not isinstance(task,str) or not 3<=len(task)<=1200:raise ValueError("Opisz prosty rekwizyt (3–1200 znaków).")
    key=os.environ.get("LOCAL_AGENT_API_KEY");headers={"Authorization":"Bearer "+key} if key else None
    prompt="Dobierz parametry jednego cywilnego rekwizytu 3D z dostępnych rodzajów. Zwróć dokładnie JSON schematu. bench=ławka, stool=stołek, table=stół, crate=skrzynia, planter=donica, bollard=słupek, streetlamp=latarnia, fence=ogrodzenie, cabinet=szafka. Wymiary w metrach; wysokość ławki obejmuje oparcie. Kolory RGB 0–1. surface wybierz wood/stone/metal/fabric/solid. Nie twórz kodu."
    r=request_json(model.url,{"model":model.model,"messages":[{"role":"system","content":prompt},{"role":"user","content":task+("\nPopraw parametry: "+error[:300] if error else "")}],"temperature":0.1,"max_tokens":300,"response_format":{"type":"json_object","schema":template_schema()}},headers=headers,timeout=180)
    spec=json.loads(r["choices"][0]["message"]["content"])
    return expand(spec)

class CreativeJobs:
    def __init__(self,root):self.root=Path(root).resolve()
    def prepare(self,recipe):
        validated=validate_recipe(recipe);self.root.mkdir(parents=True,exist_ok=True)
        jid=secrets.token_hex(12);job=self.root/jid;job.mkdir()
        (job/"recipe.json").write_text(json.dumps(validated,ensure_ascii=False,indent=2),encoding="utf-8")
        return {"job_id":jid,"recipe":validated,"directory":str(job),"note":"Fazowanie z recepty AI ograniczane do bezpiecznego wymiaru; oceniaj geometrię na prawdziwym renderze."}
    def _job(self,jid):
        if not isinstance(jid,str) or not re.fullmatch(r"[a-f0-9]{24}",jid):raise ValueError("Nieprawidłowy identyfikator.")
        job=self.root/jid
        if not job.is_dir() or job.is_symlink() or not (job/"recipe.json").is_file() or (job/"recipe.json").is_symlink():raise ValueError("Zadanie niedostępne.")
        return job
    def render(self,jid,engine):
        job=self._job(jid)
        elf=Path(engine).expanduser().resolve(strict=True)
        if not elf.is_file() or elf.name.lower() not in ("blender","blender.exe"):raise ValueError("Wybierz zaufany Blender.")
        if (job/"output").exists():raise ValueError("To zadanie już było uruchomione. Utwórz nową kopię.")
        validate_recipe(json.loads((job/"recipe.json").read_text(encoding="utf-8")))
        out=job/"output";out.mkdir()
        script=Path(__file__).with_name("creative_blender.py")
        env={k:v for k,v in os.environ.items() if not any(t in k.upper() for t in ("TOKEN","PASSWORD","API_KEY","SECRET"))};env["PYTHONNOUSERSITE"]="1"
        for k in ("HOME","USERPROFILE","XDG_CACHE_HOME","XDG_CONFIG_HOME","XDG_DATA_HOME","BLENDER_USER_CONFIG","BLENDER_USER_SCRIPTS"):
            path=job/("private-"+k.lower());path.mkdir(exist_ok=True);env[k]=str(path)
        # Only a trusted, bundled Python script receives the exact recipe and fresh output.
        cmd=[str(elf),"--background","--factory-startup","--disable-autoexec","--threads","4","--python-exit-code","1","--python",str(script),"--",str(job/"recipe.json"),str(out)]
        with (job/"blender.log").open("wb") as log:
            try:result=subprocess.run(cmd,cwd=job,env=env,stdout=log,stderr=subprocess.STDOUT,timeout=240)
            except subprocess.TimeoutExpired:raise ValueError("Blender nie zakończył w limicie czasu. Sprawdź log zadania.")
        if result.returncode!=0:raise ValueError("Blender zwrócił błąd. Sprawdź log zadania: "+str(job/"blender.log"))
        return self.report(jid)
    def report(self,jid):
        job=self._job(jid);out=job/"output"
        for name in ("model.glb","model.blend","preview.png","report.json"):
            p=out/name
            if not p.is_file() or p.is_symlink() or not p.stat().st_size:raise ValueError("Brak wynikowego "+name)
        report=json.loads((out/"report.json").read_text(encoding="utf-8"))
        report["glb_verified"]=inspect_glb(out,"model.glb")
        report["files"]={name:str(out/name) for name in ("model.glb","model.blend","preview.png","report.json")}
        return report
