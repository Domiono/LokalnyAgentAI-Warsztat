"""Static check of explicitly declared Android export preset fields, never credentials."""
import re
from natural_chat import fold
from program_adapters import safe_path
BAD="Nie potwierdziłem konfiguracji eksportu. Wybierz folder Godot z jednoznacznym export_presets.cfg."
ARCH=("arm64-v8a","armeabi-v7a","x86_64","x86")
TOP={"platform","export_filter","runnable"}
OPTS={"gradle_build/use_gradle_build","package/unique_name","version/code","version/name","permissions/internet",*("architectures/"+x for x in ARCH)}
SECTION=re.compile(r"\[preset\.(0|[1-9][0-9]?)(\.options)?\]")
KEY=re.compile(r"[A-Za-z0-9_./-]{1,160}")
def request(text):
 t=" ".join(fold(text).split()).rstrip(" .!?")
 return t in ("sprawdz eksport android w godot","sprawdz konfiguracje eksportu android godot","sprawdz gotowosc eksportu android godot","sprawdz ustawienia apk godot")
def parse(body):
 if len(body.encode("utf-8"))>80000 or "\0" in body:raise ValueError(BAD)
 data={};seen=set();current=None;stack=[];pairs={")":"(","]":"[","}":"{"}
 for raw in body.removeprefix("\ufeff").splitlines():
  if len(raw)>16000:raise ValueError(BAD)
  more=bool(stack);quote=escape=False
  for i,c in enumerate(raw):
   if quote:
    if escape:escape=False
    elif c=="\\":escape=True
    elif c=='"':quote=False
   elif c=='"':quote=True
   elif c==";":raw=raw[:i];break
   elif c in "([{":
    stack.append(c)
    if len(stack)>64:raise ValueError(BAD)
   elif c in ")]}":
    if not stack or stack.pop()!=pairs[c]:raise ValueError(BAD)
  if quote:raise ValueError(BAD)
  line=raw.strip()
  if more or not line:continue
  if line.startswith("["):
   m=SECTION.fullmatch(line)
   if not m or stack:raise ValueError(BAD)
   current=(int(m[1]),bool(m[2]))
   if current in seen:raise ValueError(BAD)
   seen.add(current);data.setdefault(current,{})
   continue
  if current is None or "=" not in line:raise ValueError(BAD)
  key,value=map(str.strip,line.split("=",1))
  if not KEY.fullmatch(key):raise ValueError(BAD)
  if key not in (OPTS if current[1] else TOP):continue
  rows=data[current]
  if key in rows or stack:raise ValueError(BAD)
  rows[key]=value
 if stack or any((i,False) not in data for i,opt in data):raise ValueError(BAD)
 return data
def boolean(v):
 return "tak" if v=="true" else "nie" if v=="false" else "niepotwierdzone"
def report(body):
 data=parse(body);ids=sorted(i for (i,opt),v in data.items() if not opt and v.get("platform")=='"Android"')
 out=[f"Presety eksportu Android Godot: {len(ids)}."]
 for i in ids[:10]:
  top=data[i,False];o=data.get((i,True),{})
  flags=[boolean(o.get("architectures/"+a)) for a in ARCH]
  out.append(f"Preset {i}: ARM64 {flags[0]}, ARMv7 {flags[1]}, x86_64 {flags[2]}, x86 {flags[3]}.")
  if flags[0]=="nie":out.append("• ARM64 jest jawnie wyłączone: sprawdź to dla nowoczesnego telefonu ARM64.")
  if all(v=="nie" for v in flags):out.append("• Wszystkie cztery architektury jawnie wyłączone.")
  package=o.get("package/unique_name","")
  pkg=package[1:-1] if re.fullmatch(r'"[A-Za-z][A-Za-z0-9_]*(?:\.[A-Za-z][A-Za-z0-9_]*){1,15}"',package) else "niepotwierdzony"
  code=o.get("version/code","")
  code=code if re.fullmatch(r"[1-9][0-9]{0,9}",code) else "niepotwierdzony"
  out.append(f"Pakiet: {pkg}; kod wersji: {code}; Gradle: {boolean(o.get('gradle_build/use_gradle_build'))}; INTERNET: {boolean(o.get('permissions/internet'))}.")
  f=top.get("export_filter")
  out.append("Filtr zasobów: "+(f[1:-1] if f in ('"all_resources"','"scenes"','"resources"','"exclude"','"customized"') else "niepotwierdzony")+".")
 if len(ids)>10:out.append("Pokazuję pierwszych 10 presetów.")
 out.append("Tylko jawne deklaracje export_presets.cfg. Nie analizuję ani nie wyświetlam wartości pól podpisywania, nie uruchamiam Godota, eksportu, Gradle ani APK; nie potwierdzam zgodności urządzenia.")
 return "\n".join(out)
def run(w):
 safe_path(w.root,"project.godot",{".godot"})
 p=safe_path(w.root,"export_presets.cfg",{".cfg"})
 with p.open("rb") as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError(BAD)
 return report(raw.decode("utf-8-sig"))
