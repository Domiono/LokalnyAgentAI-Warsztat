"""Generate/audit generic bounded offline dataflow app source; optional trusted local APK."""
import hashlib,io,json,re,zipfile,stat
import goal_contract068 as c
import flow_graph070 as g
from docx_program069 import toolchain,toolchain_status
KIND="flow_program070"
NAMES={"AndroidManifest.xml","README.txt","src/pl/bob/flow/FlowActivity.java","assets/goal.json","assets/app.html"}
BAD="Nie potwierdziłem bezpiecznego grafu programu lub jego źródeł. Niczego nie zbudowałem."
def digest(x):return hashlib.sha256(x).hexdigest()
def package_for(goal):g.compile_goal(goal);return "pl.bob.flow.f"+c.digest(goal)[:12]
def manifest(goal):
 return ('<manifest xmlns:android="http://schemas.android.com/apk/res/android" package="'+package_for(goal)+'" android:versionCode="1" android:versionName="1.0"><uses-sdk android:minSdkVersion="28" android:targetSdkVersion="35"/><application android:label="Bob Program" android:theme="@android:style/Theme.Material.Light.NoActionBar" android:allowBackup="false" android:usesCleartextTraffic="false"><activity android:name="pl.bob.flow.FlowActivity" android:exported="true"><intent-filter><action android:name="android.intent.action.MAIN"/><category android:name="android.intent.category.LAUNCHER"/></intent-filter></activity></application></manifest>\n').encode()
def members(goal):
 html,r=g.create(goal,c.digest(goal));static=g.template()
 return {"AndroidManifest.xml":manifest(goal),"README.txt":static["README.txt"],"src/pl/bob/flow/FlowActivity.java":static["src/pl/bob/flow/FlowActivity.java"],"assets/goal.json":c.canonical(goal).encode(),"assets/app.html":html}
def source_archive(goal):
 out=io.BytesIO()
 with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
  for n,b in sorted(members(goal).items()):
   i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
 raw=out.getvalue()
 if source_goal(raw)!=goal:raise ValueError(BAD)
 return raw
def source_goal(raw):
 try:
  if not isinstance(raw,bytes) or not 22<=len(raw)<=65536 or raw[-22:-18]!=b"PK\x05\x06" or raw[-2:]!=b"\0\0":return None
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   if len(z.namelist())!=len(NAMES) or set(z.namelist())!=NAMES or any(i.is_dir() or stat.S_ISLNK(i.external_attr>>16) or i.file_size>20000 for i in z.infolist()):return None
   goal=json.loads(z.read("assets/goal.json"))
   if any(z.read(n)!=b for n,b in members(goal).items()):return None
   return goal
 except (ValueError,OSError,TypeError,KeyError,zipfile.BadZipFile,UnicodeError,RecursionError):return None
def build_archive(raw):
 goal=source_goal(raw)
 if goal is None:raise ValueError(BAD)
 from app_build069 import build_verified
 return build_verified(raw,NAMES,package_for(goal),KIND,"Bob-Flow",toolchain())
def anchor(raw,state,source=None):
 if source is None:source=raw
 return {"kind":KIND,"source_sha":digest(source),"archive_sha":digest(raw),"build_state":state}
def recognized_anchor(a):
 return isinstance(a,dict) and set(a)=={"kind","source_sha","archive_sha","build_state"} and a.get("kind")==KIND and a.get("build_state") in ("source_ready","apk_ready") and all(isinstance(a.get(k),str) and re.fullmatch("[a-f0-9]{64}",a[k]) for k in ("source_sha","archive_sha"))
def _built(raw,a):
 if not isinstance(raw,bytes) or not recognized_anchor(a) or a["build_state"]!="apk_ready" or a["archive_sha"]!=digest(raw) or not 22<=len(raw)<=8*1024*1024:return None
 try:
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   if len(z.namelist())!=3 or set(z.namelist())!={"Bob-Flow.apk","Bob-Flow-source.zip","build-proof.json"} or any(i.file_size>2*1024*1024 for i in z.infolist()):return None
   apk=z.read("Bob-Flow.apk");source=z.read("Bob-Flow-source.zip");proof=json.loads(z.read("build-proof.json"));goal=source_goal(source)
   if goal is None or a!=anchor(raw,"apk_ready",source):return None
   fixed={"kind":KIND,"source_sha":digest(source),"apk_sha":digest(apk),"package":package_for(goal),"version_code":1,"version_name":"1.0","build_tools":"36.0.0","platform":35,"signature_verified":True,"test_key_ephemeral":True,"installed":False,"device_tested":False,"permissions":[]}
   if not isinstance(proof,dict) or set(proof)!=set(fixed)|{"java_version","certificate_sha"} or any(proof[k]!=v or type(proof[k]) is not type(v) for k,v in fixed.items()):return None
   if not isinstance(proof["java_version"],str) or not 1<=len(proof["java_version"])<=200 or not isinstance(proof["certificate_sha"],str) or not re.fullmatch("[a-fA-F0-9]{64}",proof["certificate_sha"]):return None
   with zipfile.ZipFile(io.BytesIO(apk)) as app:
    if len(set(app.namelist()))!=len(app.namelist()) or not {"AndroidManifest.xml","classes.dex","assets/app.html","assets/goal.json"}.issubset(app.namelist()):return None
    for n in ("assets/app.html","assets/goal.json"):
     if app.getinfo(n).file_size>20000 or app.read(n)!=members(goal)[n]:return None
   return apk,source
 except (ValueError,OSError,TypeError,KeyError,zipfile.BadZipFile,UnicodeError,RecursionError):return None
def verified_apk(raw,a):
 b=_built(raw,a);return b[0] if b else None
def valid_archive(raw,a):
 if not recognized_anchor(a) or not isinstance(raw,bytes):return False
 if a==anchor(raw,"source_ready"):return source_goal(raw) is not None
 return _built(raw,a) is not None
def message(goal):
 spec=g.compile_goal(goal)
 return "Przygotowałem zweryfikowane źródła programu Android i HTML (ZIP). "+spec["title"]+". Pola: "+", ".join(n["label"] for n in spec["nodes"] if n["op"]=="number")+". Obliczenia, porównania i wyniki działają lokalnie; nie zapisuję danych. To źródła, nie APK."
def build_unavailable():
 return "Źródła ZIP są gotowe. Nie potwierdziłem lokalnego Android SDK/JDK, więc nie powstał APK. Niczego nie wysłałem ani nie zainstalowałem."
