"""Constrained declarative 3D recipe and trusted Blender job planner.
No model-provided code, paths, shell commands, or arbitrary imports.
"""
import json, math, re, secrets, subprocess, os, sys, tempfile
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
    mats=[];ids=set();filenames=set()
    for m in value["materials"]:
        if not isinstance(m,dict) or set(m)!={"id","color","roughness","metallic","texture"}:raise ValueError("Nieprawidłowy materiał.")
        name=m["id"]
        if not isinstance(name,str) or not ID.fullmatch(name) or name.casefold() in filenames:raise ValueError("Nieprawidłowy identyfikator materiału.")
        filenames.add(name.casefold())
        if m["texture"] not in TEXTURES:raise ValueError("Nieznany typ tekstury.")
        ids.add(name);mats.append({"id":name,"color":vec(m["color"],3,0,1,"kolor"),"roughness":num(m["roughness"],0.05,1,"roughness"),"metallic":num(m["metallic"],0,1,"metallic"),"texture":m["texture"]})
    parts=[];names=set()
    for p in value["parts"]:
        if not isinstance(p,dict) or set(p)-{"uv_phase_index"}!={"name","shape","position","size","rotation","material","bevel"}:raise ValueError("Nieprawidłowa część.")
        name=p["name"]
        if not isinstance(name,str) or not ID.fullmatch(name) or name in names:raise ValueError("Powtórzona lub niedozwolona nazwa części.")
        if p["shape"] not in SHAPES or not isinstance(p["material"],str) or p["material"] not in ids:raise ValueError("Nieznany kształt lub materiał.")
        size=vec(p["size"],3,0.015,20,"wymiary")
        bevel=num(p["bevel"],0,min(0.2,min(size)*0.45),"fazowanie")
        names.add(name);parts.append({"name":name,"shape":p["shape"],"position":vec(p["position"],3,-20,20,"pozycja"),"size":size,"rotation":vec(p["rotation"],3,-180,180,"obrót"),"material":p["material"],"bevel":bevel})
        if "uv_phase_index" in p:
            phase=p["uv_phase_index"]
            if type(phase) is not int or not 0<=phase<MAX_PARTS:raise ValueError("Nieprawidłowa faza UV.")
            parts[-1]["uv_phase_index"]=phase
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
    from agent import request_json, LocalModel
    from managed_engine import ManagedEngine
    from creative_templates import template_schema,expand
    if not isinstance(task,str) or not 3<=len(task)<=1200:raise ValueError("Opisz prosty rekwizyt (3–1200 znaków).")
    key=os.environ.get("LOCAL_AGENT_API_KEY");headers={"Authorization":"Bearer "+key} if key else None
    prompt="Dobierz parametry jednego cywilnego rekwizytu 3D z dostępnych rodzajów. Zwróć dokładnie JSON schematu. bench=ławka, stool=stołek, table=stół, crate=skrzynia, planter=donica, bollard=słupek, streetlamp=latarnia, fence=ogrodzenie, cabinet=szafka, chair=krzesło. Wymiary w metrach; wysokość ławki obejmuje oparcie. Kolory RGB 0–1. surface wybierz wood/stone/metal/fabric/solid. Nie twórz kodu."
    from conversation_failure070 import TextEngineUnavailable,TextResponseInvalid,ABSENT,INVALID,request_local,choice
    if getattr(model,"text_available",True) is False:raise TextEngineUnavailable(ABSENT)
    # Only an explicitly unavailable engine or known transport/response failure
    # becomes a no-output receipt. Unexpected programming errors remain errors.
    if isinstance(model,ManagedEngine) and model.client_factory is LocalModel:model=model.ensure()
    transport=model._owned_json if type(model) is LocalModel else request_json
    r=request_local(transport,model.url,{"model":model.model,"messages":[{"role":"system","content":prompt},{"role":"user","content":task+("\nPopraw parametry: "+error[:300] if error else "")}],"temperature":0.1,"max_tokens":300,"response_format":{"type":"json_object","schema":template_schema()}},headers=headers,timeout=180)
    selected,msg=choice(r)
    if selected.get("finish_reason")=="length":raise TextResponseInvalid(INVALID)
    try:spec=json.loads(msg["content"])
    except json.JSONDecodeError as exc:raise TextResponseInvalid(INVALID) from exc
    try:return expand(spec)
    except ValueError as exc:raise TextResponseInvalid(INVALID) from exc

class CreativeJobs:
    def __init__(self,root,*,before_compute=None):self.root=Path(root).resolve();self.before_compute=before_compute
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
    @staticmethod
    def _read_json(path):
        if path.is_symlink() or not path.is_file() or path.stat().st_size > 65536:
            raise ValueError("Brak prawidłowych danych zadania.")
        with path.open("rb") as f:
            raw = f.read(65537)
        if not 0 < len(raw) <= 65536:
            raise ValueError("Przekroczony limit danych zadania.")
        return json.loads(raw.decode("utf-8"))

    @classmethod
    def _inspect(cls, out, recipe):
        if out.is_symlink() or not out.is_dir():
            raise ValueError("Brak katalogu wynikowego.")
        report = cls._read_json(out / "report.json")
        maps = sorted(m["id"] + "_" + suffix + ".png" for m in recipe["materials"]
                      if m["texture"] != "solid" for suffix in ("basecolor", "normal", "orm"))
        if (not isinstance(report, dict) or report.get("name") != recipe["name"]
                or report.get("objects") != len(recipe["parts"])
                or report.get("materials") != len(recipe["materials"])
                or report.get("texture_files") != maps):
            raise ValueError("Raport nie pasuje do recepty Blendera.")
        for name in ("model.glb", "model.blend", "preview.png", *maps):
            p = out / name
            if p.is_symlink() or not p.is_file() or not p.stat().st_size:
                raise ValueError("Brak wynikowego " + name)
        report["glb_verified"] = inspect_glb(out, "model.glb")
        return report

    @staticmethod
    def _paths(report, out):
        report["files"] = {name: str(out / name) for name in
                           ("model.glb", "model.blend", "preview.png", "report.json")}
        return report

    def render(self, jid, engine, *, expected_recipe=None, verify_output=None, surface=None):
        """Publish a complete job in one rename. Failed renders remain retryable."""
        job = self._job(jid)
        elf = Path(engine).expanduser().resolve(strict=True)
        if not elf.is_file() or elf.name.lower() not in ("blender", "blender.exe"):
            raise ValueError("Wybierz zaufany Blender.")
        final = job / "output"
        if final.exists() or final.is_symlink():
            raise ValueError("To zadanie już było uruchomione. Utwórz nową kopię.")
        recipe = validate_recipe(self._read_json(job / "recipe.json"))
        if expected_recipe is not None and recipe != expected_recipe:
            raise ValueError("Recepta uległa zmianie. Sprawdź ją ponownie.")
        script = Path(__file__).with_name("creative_blender.py")
        if script.is_symlink() or not script.is_file():
            raise ValueError("Brak dołączonego skryptu Blendera.")
        with tempfile.TemporaryDirectory(prefix="render-", dir=job) as work_dir:
            work = Path(work_dir)
            # Blender gets a private copy of the exact approved data. Neither
            # the command nor the executable ever comes from the recipe.
            source = work / "recipe.json"
            source.write_text(json.dumps(recipe, ensure_ascii=False), encoding="utf-8")
            out = work / "output"
            out.mkdir()
            env = {k: v for k, v in os.environ.items()
                   if not any(t in k.upper() for t in ("TOKEN", "PASSWORD", "API_KEY", "SECRET"))}
            env["PYTHONNOUSERSITE"] = "1"
            for key in ("HOME", "USERPROFILE", "XDG_CACHE_HOME", "XDG_CONFIG_HOME", "XDG_DATA_HOME",
                        "BLENDER_USER_CONFIG", "BLENDER_USER_SCRIPTS", "TMP", "TEMP", "TMPDIR"):
                path = work / ("private-" + key.lower())
                path.mkdir()
                env[key] = str(path)
            cmd = [str(elf), "--background", "--factory-startup", "--disable-autoexec",
                   "--threads", "4", "--python-exit-code", "1", "--python", str(script),
                   "--", str(source), str(out)]
            if surface is not None:
                # The optional override lives in this private render directory. Command
                # arguments never contain user paths, map filenames or shader scripts.
                from surface_detail059 import KINDS
                if (surface["kind"] not in KINDS or surface["resolution"] not in (256, 512)
                        or recipe["materials"][0]["texture"] == "solid"):
                    raise ValueError("Nieobsługiwany wariant materiału.")
                for channel in ("basecolor", "normal", "orm"):
                    data = surface[channel]
                    if not isinstance(data, bytes) or not 1 <= len(data) <= 1024*1024:
                        raise ValueError("Nieprawidłowa mapa materiału.")
                    with (work / ("pbr_" + channel + ".png")).open("xb") as file:
                        if file.write(data) != len(data):
                            raise OSError("Niepełny zapis mapy.")
                cmd += [surface["kind"], str(surface["resolution"])]
            if self.before_compute is not None:self.before_compute()
            log = work / "blender.log"
            try:
                with log.open("xb") as stream:
                    result = subprocess.run(cmd, cwd=work, env=env, stdout=stream,
                                            stderr=subprocess.STDOUT, timeout=240)
            except subprocess.TimeoutExpired as e:
                raise ValueError("Blender przekroczył limit czasu. Możesz ponowić renderowanie.") from e
            finally:
                if log.is_file() and not log.is_symlink():
                    log.replace(job / "blender.log")
            if result.returncode:
                raise ValueError("Blender przerwał pracę. Możesz ponowić renderowanie.")
            report = self._inspect(out, recipe)
            if surface is not None:
                first = recipe["materials"][0]["id"]
                if report.get("pbr") != {"kind": surface["kind"], "resolution": surface["resolution"]}:
                    raise ValueError("Nie potwierdziłem materiału w wyniku.")
                for channel in ("basecolor", "normal", "orm"):
                    image = out / (first + "_" + channel + ".png")
                    if image.stat().st_size != len(surface[channel]) or image.read_bytes() != surface[channel]:
                        raise ValueError("Nie potwierdziłem zgodności mapy po renderowaniu.")
            if verify_output is not None:
                verify_output(out, report)
            if validate_recipe(self._read_json(job / "recipe.json")) != recipe:
                raise ValueError("Recepta zmieniła się podczas renderowania. Wynik został odrzucony.")
            if final.exists() or final.is_symlink():
                raise ValueError("Istnieje już wynik tej recepty.")
            out.rename(final)
        return self._paths(report, final)

    def report(self, jid):
        job = self._job(jid)
        out = job / "output"
        recipe = validate_recipe(self._read_json(job / "recipe.json"))
        return self._paths(self._inspect(out, recipe), out)
