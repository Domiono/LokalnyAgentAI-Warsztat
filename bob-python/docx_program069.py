"""Generate and optionally build the fixed audited DOCX viewer offline.
Never execute supplied project code, select arbitrary sources, upload documents or install APKs.
"""
import base64,hashlib,io,json,os,secrets,shutil,subprocess,tempfile,zipfile
from pathlib import Path
from docx_source069 import SOURCE,SOURCE_SHA
KIND="docx_program069"
NAMES={"AndroidManifest.xml","README.txt","src/pl/bob/docxviewer/DocxReader.java","src/pl/bob/docxviewer/ViewerActivity.java"}
MESSAGE=("Przygotowałem działające źródła prostego czytnika DOCX na Androida (ZIP). "
         "Otwiera wybrany dokument lokalnie, wyświetla tekst i akapity; bez edycji, dokładnego układu stron ani obrazów. "
         "Nie pobiera nic z internetu. APK to osobny wynik kompilacji, a instalacja wymaga Twojej decyzji.")
UNAVAILABLE=("Można przygotować APK, ale na tym urządzeniu nie potwierdziłem kompletnego lokalnego Android SDK i JDK. "
             "Źródła ZIP są gotowe. Potrzebny jest komputer ze skonfigurowanym Android SDK (platforma 35, Build Tools 36.0.0) i JDK. Nie pobieram narzędzi automatycznie; niczego nie wysłałem i nie zainstalowałem.")
def digest(raw):return hashlib.sha256(raw).hexdigest()
def source_archive():
 if digest(SOURCE)!=SOURCE_SHA:raise ValueError("Niepotwierdzone źródło.")
 with zipfile.ZipFile(io.BytesIO(SOURCE)) as z:
  assert set(z.namelist())==NAMES and len(z.namelist())==len(NAMES)
 return SOURCE
def toolchain():
 # Only configured local SDK, never invoke package managers/downloads.
 home=os.environ.get("ANDROID_HOME") or os.environ.get("ANDROID_SDK_ROOT")
 if not home:return None
 root=Path(home).expanduser().resolve()
 b=root/"build-tools"/"36.0.0"
 alt=root/"build-tools"/"android-16"
 if not b.is_dir() and alt.is_dir():b=alt
 p=b/"source.properties"
 try:
  if not p.is_file() or "Pkg.Revision=36.0.0" not in p.read_text(encoding="utf-8").replace(" ",""):return None
 except OSError:return None
 java_home=os.environ.get("JAVA_HOME")
 def binary(n):
  name=n+(".exe" if os.name=="nt" else "")
  path=Path(java_home)/"bin"/name if java_home else Path(shutil.which(name) or "")
  return path.resolve() if path.is_file() else None
 java= binary("java");keytool=binary("keytool")
 if java is None or keytool is None:return None
 d={"java":java,"keytool":keytool,"android":root/"platforms/android-35/android.jar","aapt2":b/("aapt2.exe" if os.name=="nt" else "aapt2"),"zipalign":b/("zipalign.exe" if os.name=="nt" else "zipalign"),"d8":b/"lib/d8.jar","signer":b/"lib/apksigner.jar"}
 if not all(v.is_file() for v in d.values()):return None
 return d
def toolchain_status():return toolchain() is not None
def capability():return "Potrafię przygotować źródła i spróbować lokalnej kompilacji APK. Instalacja to osobne działanie." if toolchain_status() else "Potrafię przygotować źródła czytnika DOCX. Do APK potrzebny jest lokalny zestaw SDK/JDK lub osobno zatwierdzony warsztat. Instalacja to osobne działanie."
def build_archive():
 from app_build069 import build_verified
 return build_verified(source_archive(),NAMES,"pl.bob.docxviewer",KIND,"Bob-DOCX",toolchain())
def anchor(raw,state):
 return {"kind":KIND,"source_sha":SOURCE_SHA,"archive_sha":digest(raw),"build_state":state}
def verified_apk(raw,prior):
 import re
 try:
  if not isinstance(raw,bytes) or not 22<=len(raw)<=8*1024*1024 or raw[-22:-18]!=b"PK\x05\x06" or raw[-2:]!=b"\0\0" or prior!=anchor(raw,"apk_ready"):return None
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   if len(z.namelist())!=3 or set(z.namelist())!={"Bob-DOCX.apk","Bob-DOCX-source.zip","build-proof.json"}:return None
   if any(i.file_size>2*1024*1024 for i in z.infolist()):return None
   app=z.read("Bob-DOCX.apk");proof=json.loads(z.read("build-proof.json"))
   fixed={"kind":KIND,"source_sha":SOURCE_SHA,"apk_sha":digest(app),"package":"pl.bob.docxviewer","version_code":1,"version_name":"1.0","build_tools":"36.0.0","platform":35,"signature_verified":True,"test_key_ephemeral":True,"installed":False,"device_tested":False,"permissions":[]}
   if z.read("Bob-DOCX-source.zip")!=source_archive() or not isinstance(proof,dict) or set(proof)!=set(fixed)|{"java_version","certificate_sha"} or any(proof[k]!=v or type(proof[k]) is not type(v) for k,v in fixed.items()):return None
   if not isinstance(proof["java_version"],str) or not 1<=len(proof["java_version"])<=200 or not isinstance(proof["certificate_sha"],str) or not re.fullmatch(r"[a-fA-F0-9]{64}",proof["certificate_sha"]):return None
   with zipfile.ZipFile(io.BytesIO(app)) as apk:
    if "AndroidManifest.xml" not in apk.namelist() or "classes.dex" not in apk.namelist():return None
   return app
 except (ValueError,OSError,zipfile.BadZipFile,KeyError,TypeError):return None
def valid_archive(raw,prior):
 if not isinstance(raw,bytes) or not isinstance(prior,dict):return False
 if prior==anchor(raw,"source_ready"):return raw==source_archive()
 return verified_apk(raw,prior) is not None
def verified_archive(chat,prior):
 if not isinstance(prior,dict) or set(prior)!={"kind","source_sha","archive_sha","build_state"} or prior["kind"]!=KIND or prior["source_sha"]!=SOURCE_SHA:return None
 row=chat.db.execute("SELECT id,role FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
 if not row or row[1]!="assistant" or chat.last_anchor()!=prior:return None
 try:
  raw=chat.download_archive066(row[0])
  return raw if valid_archive(raw,prior) else None
 except (ValueError,OSError,zipfile.BadZipFile,KeyError):return None
def handle(chat,text,action,prior=None):
 if action not in ("create","create_build","build","status"):raise ValueError("Nieznana czynność.")
 raw=verified_archive(chat,prior) if prior else None
 chat.add("user",text)
 if prior and raw is None:return chat.result("Nie potwierdziłem poprzedniego pliku źródłowego. Poproś o przygotowanie czytnika ponownie.")
 if action=="status" and prior is None:return chat.result(capability())
 if action=="create_build":action="build"
 if raw is None:raw=source_archive()
 state=prior["build_state"] if prior else "source_ready"
 message=MESSAGE
 if action=="status":
  message=("APK jest już w zachowanym ZIP. Nie zainstalowałem go." if state=="apk_ready" else ("Mam lokalny zestaw SDK/JDK; mogę spróbować zbudować APK po poleceniu. Nie zainstaluję go sam." if toolchain_status() else UNAVAILABLE))
 if action=="build" and state=="apk_ready":message="APK jest już w zachowanym ZIP. Podpis był zweryfikowany; nie kompilowałem ponownie ani nie instalowałem."
 if action=="build" and state!="apk_ready":
  try:raw=build_archive();state="apk_ready";message="Zbudowałem testowo podpisany APK i sprawdziłem podpis oraz pakiet. ZIP zawiera APK, źródła i raport. Nie instalowałem ani nie testowałem go na telefonie. Kolejna kompilacja użyje innego testowego klucza, więc nie jest aktualizacją tego APK. Kliknij „Pobierz APK czytnika”, aby zapisać ten APK. Następnie skopiuj plik na telefon przez kabel; sam zdecydujesz, czy otworzyć go w instalatorze systemu."
  except FileNotFoundError:message=UNAVAILABLE
  except (OSError,ValueError,AssertionError,subprocess.SubprocessError):message="Kompilacja nie została potwierdzona. Zachowałem źródła ZIP; nie twierdzę, że powstał APK."
 return chat.result(message,anchor(raw,state),model_archive=base64.b64encode(raw).decode("ascii"))
