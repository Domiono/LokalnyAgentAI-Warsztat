"""User-defined typed offline Android form. Fixed audited code; schema only is variable."""
import base64,hashlib,io,json,re,subprocess,zipfile
from native_form_template069 import TEMPLATE,SHA
from form_app064 import parse
from docx_program069 import toolchain,toolchain_status
KIND="native_form069"
STATIC={"README.txt","src/pl/bob/form/FormActivity.java","src/pl/bob/form/FormRules.java"}
NAMES=STATIC|{"AndroidManifest.xml","assets/fields.json"}
BAD="Nie potwierdziłem pól formularza. Podaj od 1 do 8 nazw i rodzaj: tekst, liczba lub data. Niczego nie zbudowałem."
UNAVAILABLE="Źródła ZIP są gotowe. Nie potwierdziłem lokalnego Android SDK/JDK, więc nie powstał APK. Nie wysłałem ani nie zainstalowałem programu."
def digest(x):return hashlib.sha256(x).hexdigest()
def parse_fields(body):return parse(body)
def checked(fields):
 if not isinstance(fields,list) or not all(isinstance(f,dict) and set(f)=={"label","type"} and isinstance(f["label"],str) and isinstance(f["type"],str) for f in fields):raise ValueError(BAD)
 if parse(", ".join(f["label"]+" ("+f["type"]+")" for f in fields))!=fields:raise ValueError(BAD)
 return [{"label":f["label"],"type":f["type"]} for f in fields]
def schema(fields):return json.dumps(checked(fields),ensure_ascii=False,separators=(",",":")).encode()
def package_for(fields):return "pl.bob.form.f"+digest(schema(fields))[:12]
def manifest(fields):
 return ('<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="'+package_for(fields)+'" android:versionCode="1" android:versionName="1.0"><uses-sdk android:minSdkVersion="28" android:targetSdkVersion="35"/><application android:label="Bob Formularz" android:theme="@android:style/Theme.Material.Light.NoActionBar" android:allowBackup="false" android:usesCleartextTraffic="false"><activity android:name="pl.bob.form.FormActivity" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>\n').encode()
def static():
 if digest(TEMPLATE)!=SHA:raise ValueError(BAD)
 with zipfile.ZipFile(io.BytesIO(TEMPLATE)) as z:
  if len(z.namelist())!=len(STATIC) or set(z.namelist())!=STATIC:raise ValueError(BAD)
  return {n:z.read(n) for n in STATIC}
def source_archive(fields):
 data={**static(),"AndroidManifest.xml":manifest(fields),"assets/fields.json":schema(fields)}
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  for n,b in sorted(data.items()):
   i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
 return out.getvalue()
def source_fields(raw):
 try:
  if not isinstance(raw,bytes) or not 22<=len(raw)<=65536 or raw[-22:-18]!=b"PK\x05\x06" or raw[-2:]!=b"\0\0":return None
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   if len(z.namelist())!=len(NAMES) or set(z.namelist())!=NAMES or any(i.file_size>65536 for i in z.infolist()):return None
   fields=checked(json.loads(z.read("assets/fields.json")))
   if z.read("assets/fields.json")!=schema(fields) or z.read("AndroidManifest.xml")!=manifest(fields):return None
   if any(z.read(n)!=b for n,b in static().items()):return None
   return fields
 except (ValueError,OSError,TypeError,KeyError,zipfile.BadZipFile,UnicodeError):return None
def build_archive(raw):
 fields=source_fields(raw)
 if fields is None:raise ValueError(BAD)
 from app_build069 import build_verified
 return build_verified(raw,NAMES,package_for(fields),KIND,"Bob-Form",toolchain())
def anchor(raw,state,source=None):
 if source is None:source=raw
 return {"kind":KIND,"source_sha":digest(source),"archive_sha":digest(raw),"build_state":state}
def recognized_anchor(a):
 return isinstance(a,dict) and set(a)=={"kind","source_sha","archive_sha","build_state"} and a.get("kind")==KIND and a.get("build_state") in ("source_ready","apk_ready") and all(isinstance(a.get(k),str) and re.fullmatch("[a-f0-9]{64}",a[k]) for k in ("source_sha","archive_sha"))
def _built(raw,prior):
 if not isinstance(raw,bytes) or not recognized_anchor(prior) or prior["build_state"]!="apk_ready" or prior["archive_sha"]!=digest(raw) or not 22<=len(raw)<=8*1024*1024 or raw[-22:-18]!=b"PK\x05\x06" or raw[-2:]!=b"\0\0":return None
 try:
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   if len(z.namelist())!=3 or set(z.namelist())!={"Bob-Form.apk","Bob-Form-source.zip","build-proof.json"} or any(i.file_size>2*1024*1024 for i in z.infolist()):return None
   app=z.read("Bob-Form.apk");source=z.read("Bob-Form-source.zip");proof=json.loads(z.read("build-proof.json"));fields=source_fields(source)
   if fields is None or prior!=anchor(raw,"apk_ready",source):return None
   fixed={"kind":KIND,"source_sha":digest(source),"apk_sha":digest(app),"package":package_for(fields),"version_code":1,"version_name":"1.0","build_tools":"36.0.0","platform":35,"signature_verified":True,"test_key_ephemeral":True,"installed":False,"device_tested":False,"permissions":[]}
   if not isinstance(proof,dict) or set(proof)!=set(fixed)|{"java_version","certificate_sha"} or any(proof[k]!=v or type(proof[k]) is not type(v) for k,v in fixed.items()):return None
   if not isinstance(proof["java_version"],str) or not 1<=len(proof["java_version"])<=200 or not isinstance(proof["certificate_sha"],str) or not re.fullmatch("[a-fA-F0-9]{64}",proof["certificate_sha"]):return None
   with zipfile.ZipFile(io.BytesIO(app)) as apk:
    if len(apk.namelist())>128 or len(set(apk.namelist()))!=len(apk.namelist()) or not {"AndroidManifest.xml","classes.dex","assets/fields.json"}.issubset(apk.namelist()) or apk.getinfo("assets/fields.json").file_size>4096 or apk.read("assets/fields.json")!=schema(fields):return None
   return app,source
 except (ValueError,OSError,TypeError,KeyError,zipfile.BadZipFile,UnicodeError):return None
def verified_apk(raw,prior):
 b=_built(raw,prior);return b[0] if b else None
def valid_archive(raw,prior):
 if not recognized_anchor(prior) or not isinstance(raw,bytes):return False
 if prior==anchor(raw,"source_ready"):return source_fields(raw) is not None
 return _built(raw,prior) is not None
def verified_archive(chat,prior):
 if not recognized_anchor(prior):return None
 row=chat.db.execute("SELECT id,role FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
 if not row or row[1]!="assistant" or chat.last_anchor()!=prior:return None
 try:
  raw=chat.download_archive066(row[0]);return raw if valid_archive(raw,prior) else None
 except (ValueError,OSError,TypeError):return None
def message(fields):
 return "Przygotowałem źródła aplikacji Android (ZIP). Pola: "+", ".join(f["label"]+" ("+f["type"]+")" for f in fields)+". Wpisy (do 1000) pozostają lokalnie także po zamknięciu programu; CSV zapisujesz przez systemowy wybór pliku. To źródła, nie APK."
def handle(chat,text,action,prior=None,fields=None):
 if action not in ("create","create_build","build","status"):raise ValueError(BAD)
 raw=verified_archive(chat,prior) if prior else None
 chat.add("user",text)
 if prior and raw is None:return chat.result("Nie potwierdziłem poprzedniego formularza. Nie buduję APK.")
 if prior is None and action=="status":return chat.result("Potrafię przygotować natywny formularz Android z podanej listy pól. APK wymaga lokalnego SDK/JDK; instalacja jest osobna.")
 if raw is None:
  try:raw=source_archive(fields)
  except (ValueError,TypeError):return chat.result(BAD)
 state=prior["build_state"] if prior else "source_ready"
 source=raw if state=="source_ready" else _built(raw,prior)[1]
 fields=source_fields(source);answer=message(fields)
 if action=="status":answer="APK jest już w zachowanym ZIP. Nie instalowałem." if state=="apk_ready" else ("Źródła są gotowe; mogę spróbować lokalnej kompilacji po poleceniu." if toolchain_status() else UNAVAILABLE)
 if action in ("build","create_build"):
  if state=="apk_ready":answer="APK jest już w zachowanym ZIP. Nie kompilowałem ponownie ani nie instalowałem."
  else:
   try:
    built=build_archive(source);a=anchor(built,"apk_ready",source)
    if verified_apk(built,a) is None:raise ValueError(BAD)
    raw=built;state="apk_ready";answer="Zbudowałem testowo podpisany APK formularza; sprawdziłem podpis, pakiet, pola i brak uprawnień sieciowych. ZIP zawiera APK i źródła. Nie instalowałem ani nie testowałem go na telefonie. Kolejna kompilacja ma inny klucz testowy."
   except FileNotFoundError:answer=UNAVAILABLE
   except (ValueError,OSError,AssertionError,subprocess.SubprocessError):answer="Nie potwierdziłem kompilacji; zachowałem źródła ZIP. APK nie jest gotowy."
 return chat.result(answer,anchor(raw,state,source),model_archive=base64.b64encode(raw).decode("ascii"))
