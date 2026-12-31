"""Generate native calculator from validated bounded arithmetic. No eval or user code."""
import base64,hashlib,io,json,re,subprocess,zipfile
from decimal import Decimal
from native_calc_template069 import TEMPLATE,SHA
from calculator_app064 import parse
from natural_chat import fold
from docx_program069 import toolchain,toolchain_status
KIND="native_calc069"
STATIC={"README.txt","src/pl/bob/calc/CalcActivity.java","src/pl/bob/calc/CalcRules.java"}
NAMES=STATIC|{"AndroidManifest.xml","assets/spec.json"}
BAD="Nie potwierdziłem wzoru. Podaj proste nazwy pól i działanie plus, minus, razy lub przez, ewentualnie nawiasy i liczby. Niczego nie zbudowałem."
UNAVAILABLE="Źródła kalkulatora ZIP są gotowe. Nie potwierdziłem lokalnego Android SDK/JDK, więc nie powstał APK. Nie wysłałem ani nie zainstalowałem programu."
def digest(x):return hashlib.sha256(x).hexdigest()
def parse_formula(formula):
 if not isinstance(formula,str) or not 3<=len(formula)<=220:raise ValueError(BAD)
 names,ops=parse(formula)
 out=[]
 for k,v in ops:
  if k=="n":
   val=format(Decimal(str(v)),"f")
   if "." in val:val=val.rstrip("0").rstrip(".")
   out.append([k,val])
  else:out.append([k,str(v)])
 return {"formula":" ".join(fold(formula).split()),"names":names,"ops":out}
def checked(spec):
 if not isinstance(spec,dict) or set(spec)!={"formula","names","ops"}:raise ValueError(BAD)
 new=parse_formula(spec["formula"])
 if new!=spec:raise ValueError(BAD)
 return new
def schema(spec):return json.dumps(checked(spec),ensure_ascii=False,separators=(",",":")).encode()
def package_for(spec):return "pl.bob.calc.f"+digest(schema(spec))[:12]
def manifest(spec):
 return ('<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="'+package_for(spec)+'" android:versionCode="1" android:versionName="1.0"><uses-sdk android:minSdkVersion="28" android:targetSdkVersion="35"/><application android:label="Bob Kalkulator" android:theme="@android:style/Theme.Material.Light.NoActionBar" android:allowBackup="false" android:usesCleartextTraffic="false"><activity android:name="pl.bob.calc.CalcActivity" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>\n').encode()
def static():
 if digest(TEMPLATE)!=SHA:raise ValueError(BAD)
 with zipfile.ZipFile(io.BytesIO(TEMPLATE)) as z:
  if len(z.namelist())!=len(STATIC) or set(z.namelist())!=STATIC:raise ValueError(BAD)
  return {n:z.read(n) for n in STATIC}
def source_archive(formula):
 spec=parse_formula(formula) if isinstance(formula,str) else checked(formula)
 data={**static(),"AndroidManifest.xml":manifest(spec),"assets/spec.json":schema(spec)}
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  for n,b in sorted(data.items()):
   i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
 return out.getvalue()
def source_spec(raw):
 try:
  if not isinstance(raw,bytes) or not 22<=len(raw)<=65536 or raw[-22:-18]!=b"PK\x05\x06" or raw[-2:]!=b"\0\0":return None
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   if len(z.namelist())!=len(NAMES) or set(z.namelist())!=NAMES or any(i.file_size>65536 for i in z.infolist()):return None
   spec=checked(json.loads(z.read("assets/spec.json")))
   if z.read("assets/spec.json")!=schema(spec) or z.read("AndroidManifest.xml")!=manifest(spec):return None
   if any(z.read(n)!=b for n,b in static().items()):return None
   return spec
 except (ValueError,OSError,TypeError,KeyError,zipfile.BadZipFile,UnicodeError):return None
def build_archive(raw):
 spec=source_spec(raw)
 if spec is None:raise ValueError(BAD)
 from app_build069 import build_verified
 return build_verified(raw,NAMES,package_for(spec),KIND,"Bob-Calc",toolchain())
def anchor(raw,state,source=None):
 if source is None:source=raw
 return {"kind":KIND,"source_sha":digest(source),"archive_sha":digest(raw),"build_state":state}
def recognized_anchor(a):
 return isinstance(a,dict) and set(a)=={"kind","source_sha","archive_sha","build_state"} and a.get("kind")==KIND and a.get("build_state") in ("source_ready","apk_ready") and all(isinstance(a.get(k),str) and re.fullmatch("[a-f0-9]{64}",a[k]) for k in ("source_sha","archive_sha"))
def _built(raw,prior):
 if not isinstance(raw,bytes) or not recognized_anchor(prior) or prior["build_state"]!="apk_ready" or prior["archive_sha"]!=digest(raw) or not 22<=len(raw)<=8*1024*1024 or raw[-22:-18]!=b"PK\x05\x06" or raw[-2:]!=b"\0\0":return None
 try:
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   if len(z.namelist())!=3 or set(z.namelist())!={"Bob-Calc.apk","Bob-Calc-source.zip","build-proof.json"} or any(i.file_size>2*1024*1024 for i in z.infolist()):return None
   app=z.read("Bob-Calc.apk");source=z.read("Bob-Calc-source.zip");proof=json.loads(z.read("build-proof.json"));spec=source_spec(source)
   if spec is None or prior!=anchor(raw,"apk_ready",source):return None
   fixed={"kind":KIND,"source_sha":digest(source),"apk_sha":digest(app),"package":package_for(spec),"version_code":1,"version_name":"1.0","build_tools":"36.0.0","platform":35,"signature_verified":True,"test_key_ephemeral":True,"installed":False,"device_tested":False,"permissions":[]}
   if not isinstance(proof,dict) or set(proof)!=set(fixed)|{"java_version","certificate_sha"} or any(proof[k]!=v or type(proof[k]) is not type(v) for k,v in fixed.items()):return None
   if not isinstance(proof["java_version"],str) or not 1<=len(proof["java_version"])<=200 or not isinstance(proof["certificate_sha"],str) or not re.fullmatch("[a-fA-F0-9]{64}",proof["certificate_sha"]):return None
   with zipfile.ZipFile(io.BytesIO(app)) as apk:
    if len(apk.namelist())>128 or len(set(apk.namelist()))!=len(apk.namelist()) or not {"AndroidManifest.xml","classes.dex","assets/spec.json"}.issubset(apk.namelist()) or apk.getinfo("assets/spec.json").file_size>4096 or apk.read("assets/spec.json")!=schema(spec):return None
   return app,source
 except (ValueError,OSError,TypeError,KeyError,zipfile.BadZipFile,UnicodeError):return None
def verified_apk(raw,prior):
 b=_built(raw,prior);return b[0] if b else None
def valid_archive(raw,prior):
 if not recognized_anchor(prior) or not isinstance(raw,bytes):return False
 if prior==anchor(raw,"source_ready"):return source_spec(raw) is not None
 return _built(raw,prior) is not None
def verified_archive(chat,prior):
 if not recognized_anchor(prior):return None
 row=chat.db.execute("SELECT id,role FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
 if not row or row[1]!="assistant" or chat.last_anchor()!=prior:return None
 try:
  raw=chat.download_archive066(row[0]);return raw if valid_archive(raw,prior) else None
 except (ValueError,OSError,TypeError):return None
def message(spec):
 return "Przygotowałem źródła kalkulatora Android (ZIP). Wzór: "+spec["formula"]+". Pola: "+", ".join(spec["names"])+". Obliczenia dziesiętne lokalnie, wynik do 6 miejsc po przecinku. Nie zapisuję wpisywanych liczb; to źródła, nie APK."
def handle(chat,text,action,prior=None,formula=None):
 if action not in ("create","create_build","build","status"):raise ValueError(BAD)
 raw=verified_archive(chat,prior) if prior else None
 chat.add("user",text)
 if prior and raw is None:return chat.result("Nie potwierdziłem poprzedniego kalkulatora. Nie buduję APK.")
 if prior is None and action=="status":return chat.result("Potrafię przygotować natywny kalkulator Android z podanego wzoru. APK wymaga lokalnego SDK/JDK; instalacja jest osobna.")
 if raw is None:
  try:raw=source_archive(formula)
  except (ValueError,TypeError):return chat.result(BAD)
 state=prior["build_state"] if prior else "source_ready"
 source=raw if state=="source_ready" else _built(raw,prior)[1]
 spec=source_spec(source);answer=message(spec)
 if action=="status":answer="APK jest już w zachowanym ZIP. Nie instalowałem." if state=="apk_ready" else ("Źródła są gotowe; mogę spróbować lokalnej kompilacji po poleceniu." if toolchain_status() else UNAVAILABLE)
 if action in ("build","create_build"):
  if state=="apk_ready":answer="APK jest już w zachowanym ZIP. Nie kompilowałem ponownie ani nie instalowałem."
  else:
   try:
    built=build_archive(source);a=anchor(built,"apk_ready",source)
    if verified_apk(built,a) is None:raise ValueError(BAD)
    raw=built;state="apk_ready";answer="Zbudowałem testowo podpisany APK kalkulatora; potwierdziłem podpis, pakiet, wzór i pola oraz brak uprawnień sieciowych. ZIP zawiera APK i źródła. Nie instalowałem ani nie testowałem go na telefonie. Kolejna kompilacja ma inny klucz testowy."
   except FileNotFoundError:answer=UNAVAILABLE
   except (ValueError,OSError,AssertionError,subprocess.SubprocessError):answer="Nie potwierdziłem kompilacji; zachowałem źródła ZIP. APK nie jest gotowy."
 return chat.result(answer,anchor(raw,state,source),model_archive=base64.b64encode(raw).decode("ascii"))
