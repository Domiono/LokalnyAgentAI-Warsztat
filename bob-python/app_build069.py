"""Offline compilation of only independently validated Bob source kinds."""
import hashlib,io,json,re,secrets,subprocess,tempfile,zipfile
from pathlib import Path
def digest(raw):return hashlib.sha256(raw).hexdigest()
def build_verified(raw,names,package,kind,stem,tc):
 if tc is None:raise FileNotFoundError("Brak lokalnego zestawu SDK/JDK.")
 if not isinstance(raw,bytes) or not re.fullmatch(r"pl\.bob\.(?:docxviewer|form\.f[0-9a-f]{12}|calc\.f[0-9a-f]{12}|timer\.f[0-9a-f]{12}|ledger\.f[0-9a-f]{12}|flow\.f[0-9a-f]{12}|document\.f[0-9a-f]{12}|collection\.f[0-9a-f]{12})",package) or stem not in ("Bob-DOCX","Bob-Form","Bob-Calc","Bob-Timer","Bob-Ledger","Bob-Flow","Bob-Document","Bob-Collection","Bob-Computed-Collection") or kind not in ("docx_program069","native_form069","native_calc069","native_timer069","native_composed_form069","flow_program070","document_flow070","collection_flow071","computed_collection075"):raise ValueError("Niepotwierdzony zakres kompilacji.")
 if kind=="docx_program069":
  from docx_program069 import source_archive,NAMES
  if raw!=source_archive() or names!=NAMES or package!="pl.bob.docxviewer" or stem!="Bob-DOCX":raise ValueError("Niepotwierdzone źródła.")
 elif kind=="native_form069":
  from native_form069 import source_fields,NAMES,package_for
  fields=source_fields(raw)
  if fields is None or names!=NAMES or package!=package_for(fields) or stem!="Bob-Form":raise ValueError("Niepotwierdzone źródła.")
 elif kind=="native_calc069":
  from native_calc069 import source_spec,NAMES,package_for
  spec=source_spec(raw)
  if spec is None or names!=NAMES or package!=package_for(spec) or stem!="Bob-Calc":raise ValueError("Niepotwierdzone źródła.")
 elif kind=="native_timer069":
  from native_timer069 import source_presets,NAMES,package_for
  spec=source_presets(raw)
  if spec is None or names!=NAMES or package!=package_for(spec) or stem!="Bob-Timer":raise ValueError("Niepotwierdzone źródła.")
 elif kind=="flow_program070":
  from flow_program070 import source_goal,NAMES,package_for
  goal=source_goal(raw)
  if goal is None or names!=NAMES or package!=package_for(goal) or stem!="Bob-Flow":raise ValueError("Niepotwierdzone źródła.")
 elif kind=="collection_flow071":
  from collection_graph071 import source_goal,NAMES,package_for
  goal=source_goal(raw)
  if goal is None or names!=NAMES or package!=package_for(goal) or stem!="Bob-Collection":raise ValueError("Niepotwierdzone źródła.")
 elif kind=="computed_collection075":
  from computed_record075 import source_goal,NAMES,package_for,STEM
  goal=source_goal(raw)
  if goal is None or names!=NAMES or package!=package_for(goal) or stem!=STEM:raise ValueError("Niepotwierdzone źródła.")
 elif kind=="document_flow070":
  from document_program070 import source_goal,NAMES,package_for
  goal=source_goal(raw)
  if goal is None or names!=NAMES or package!=package_for(goal) or stem!="Bob-Document":raise ValueError("Niepotwierdzone źródła.")
 else:
  from native_composed_form069 import source_spec,NAMES,package_for
  spec=source_spec(raw)
  if spec is None or names!=NAMES or package!=package_for(spec) or stem!="Bob-Ledger":raise ValueError("Niepotwierdzone źródła.")
 with tempfile.TemporaryDirectory(prefix="bob-app069-") as name:
  root=Path(name);src=root/"source";src.mkdir();classes=root/"classes";classes.mkdir();dex=root/"dex";dex.mkdir()
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   for n in names:
    p=src/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(z.read(n))
  # No process receives any user-supplied argument. Paths are generated privately.
  def run(*args,timeout=120):
   p=subprocess.run([str(x) for x in args],cwd=root,capture_output=True,timeout=timeout,check=True)
   return p.stdout.decode("utf-8",errors="replace")
  java=tc["java"];sources=sorted((src/"src").rglob("*.java"))
  run(java,"-m","jdk.compiler/com.sun.tools.javac.Main","-source","8","-target","8","-encoding","UTF-8","-classpath",tc["android"],"-d",classes,*sources)
  compiled=sorted(classes.rglob("*.class"));assert compiled
  run(java,"-cp",tc["d8"],"com.android.tools.r8.D8","--min-api","28","--lib",tc["android"],"--output",dex,*compiled)
  unsigned=root/"unsigned.apk";assets=["-A",src/"assets"] if (src/"assets").is_dir() else []
  run(tc["aapt2"],"link","-I",tc["android"],"--manifest",src/"AndroidManifest.xml","-o",unsigned,*assets)
  with zipfile.ZipFile(unsigned,"a",zipfile.ZIP_DEFLATED) as z:z.write(dex/"classes.dex","classes.dex")
  aligned=root/"aligned.apk";run(tc["zipalign"],"-f","4",unsigned,aligned)
  ks=root/"qa.p12";password=secrets.token_urlsafe(24)
  run(tc["keytool"],"-genkeypair","-alias","docx","-keyalg","RSA","-keysize","2048","-validity","365","-dname","CN=Bob local app test","-keystore",ks,"-storetype","PKCS12","-storepass",password,"-keypass",password)
  apk=root/(stem+".apk")
  run(java,"-jar",tc["signer"],"sign","--ks",ks,"--ks-key-alias","docx","--ks-pass","pass:"+password,"--out",apk,aligned)
  # Independent signature + manifest inspection, not an installation or device test.
  signing=run(java,"-jar",tc["signer"],"verify","--print-certs",apk)
  badging=run(tc["aapt2"],"dump","badging",apk)
  if f"package: name='{package}' versionCode='1' versionName='1.0'" not in badging or "uses-permission:" in badging or "Signer #1 certificate SHA-256 digest:" not in signing:raise ValueError("Niepotwierdzony APK.")
  app=apk.read_bytes()
  if not 1000<=len(app)<=2*1024*1024:raise ValueError("Niepotwierdzony rozmiar APK.")
  java_info=subprocess.run([str(java),"-version"],cwd=root,capture_output=True,check=True,timeout=10).stderr.decode("utf-8",errors="replace").splitlines()[0]
  cert=next(line.split(":",1)[1].strip() for line in signing.splitlines() if line.startswith("Signer #1 certificate SHA-256 digest:"))
  proof={"kind":kind,"version_code":1,"version_name":"1.0","build_tools":"36.0.0","platform":35,"java_version":java_info,"certificate_sha":cert,"source_sha":digest(raw),"apk_sha":digest(app),"package":package,"signature_verified":True,"test_key_ephemeral":True,"installed":False,"device_tested":False,"permissions":[]}
  out=io.BytesIO()
  with zipfile.ZipFile(out,"w",zipfile.ZIP_DEFLATED) as z:
   z.writestr(stem+".apk",app);z.writestr(stem+"-source.zip",raw);z.writestr("build-proof.json",json.dumps(proof,ensure_ascii=False,sort_keys=True))
  return out.getvalue()
