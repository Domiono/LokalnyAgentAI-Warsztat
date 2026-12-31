"""QA-only builder: fixed synthetic source constants, no user workspace input."""
import hashlib,json,secrets,subprocess,tempfile,zipfile
from pathlib import Path
from docx_program069 import toolchain
from android_activity_fixture069 import FILES,EXPECTED,TARGET,CALLER,OTHER,PACKAGE
def sha(x):return hashlib.sha256(x).hexdigest()
def build_pair(output):
 tc=toolchain()
 if tc is None:raise FileNotFoundError("Trusted QA SDK/JDK unavailable.")
 import android_activity_goal069 as proof
 candidate=proof.inspect(sorted(FILES),{n:b.decode("utf-8") for n,b in FILES.items()})
 assert candidate is not None and candidate[0]==TARGET and candidate[1].encode()==EXPECTED
 output=Path(output).resolve();output.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix="bob-activity-fixture069-") as name:
  root=Path(name);classes=root/"classes";classes.mkdir();dex=root/"dex";dex.mkdir()
  for p in (CALLER,OTHER):
   f=root/p;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(FILES[p])
  def run(*args,timeout=120):
   p=subprocess.run([str(x) for x in args],cwd=root,capture_output=True,timeout=timeout)
   if p.returncode:raise AssertionError(p.stderr.decode("utf-8","replace")+"\n"+p.stdout.decode("utf-8","replace"))
   return p.stdout.decode("utf-8","replace")
  java=tc["java"]
  run(java,"-m","jdk.compiler/com.sun.tools.javac.Main","-source","8","-target","8","-encoding","UTF-8","-proc:none","-classpath",tc["android"],"-d",classes,root/CALLER,root/OTHER)
  compiled=sorted(classes.rglob("*.class"));assert compiled
  run(java,"-cp",tc["d8"],"com.android.tools.r8.D8","--min-api","28","--lib",tc["android"],"--output",dex,*compiled)
  payload=(dex/"classes.dex").read_bytes()
  password=secrets.token_urlsafe(24);ks=root/"qa.p12"
  run(tc["keytool"],"-genkeypair","-alias","qa","-keyalg","RSA","-keysize","2048","-validity","10","-dname","CN=Bob synthetic activity QA","-keystore",ks,"-storetype","PKCS12","-storepass",password,"-keypass",password)
  details={}
  for label,manifest in [("before",FILES[TARGET]),("after",EXPECTED)]:
   (root/"AndroidManifest.xml").write_bytes(manifest)
   unsigned=root/(label+"-unsigned.apk");aligned=root/(label+"-aligned.apk");apk=output/(label+".apk")
   run(tc["aapt2"],"link","-I",tc["android"],"--manifest",root/"AndroidManifest.xml","-o",unsigned)
   with zipfile.ZipFile(unsigned,"a",zipfile.ZIP_DEFLATED) as z:z.writestr("classes.dex",payload)
   run(tc["zipalign"],"-f","4",unsigned,aligned)
   run(java,"-jar",tc["signer"],"sign","--ks",ks,"--ks-key-alias","qa","--ks-pass","pass:"+password,"--out",apk,aligned)
   signing=run(java,"-jar",tc["signer"],"verify","--print-certs",apk);badging=run(tc["aapt2"],"dump","badging",apk);tree=run(tc["aapt2"],"dump","xmltree",apk,"--file","AndroidManifest.xml")
   assert f"package: name='{PACKAGE}' versionCode='1' versionName='1.0'" in badging and "uses-permission:" not in badging
   assert "Signer #1 certificate SHA-256 digest:" in signing
   (output/(label+"-manifest.txt")).write_text(tree,encoding="utf-8")
   # Actual binary manifest evidence from aapt2. Note the launcher remains
   # exported while the new second Activity has an explicit false flag.
   target=PACKAGE+".DetailsActivity";chunks=tree.split("E: activity")
   hits=[x for x in chunks[1:] if target in x]
   launcher=[x for x in chunks[1:] if '=".MainActivity"' in x]
   assert len(launcher)==1
   flags_main=[line.strip() for line in launcher[0].splitlines() if "android:exported(0x01010010)" in line]
   assert len(flags_main)==1 and flags_main[0].split("=",1)[-1] in ("true","(type 0x12)0xffffffff"),flags_main
   if label=="before":assert not hits and target not in tree
   else:
    assert len(hits)==1 and "E: intent-filter" not in hits[0]
    flags=[line.strip() for line in hits[0].splitlines() if "android:exported(0x01010010)" in line]
    assert len(flags)==1 and flags[0].split("=",1)[-1] in ("false","(type 0x12)0x0"),flags
   with zipfile.ZipFile(apk) as z:assert z.read("classes.dex")==payload
   cert=next(line.split(":",1)[1].strip() for line in signing.splitlines() if line.startswith("Signer #1 certificate SHA-256 digest:"))
   details[label]={"apk_sha":sha(apk.read_bytes()),"manifest_sha":sha(manifest),"dex_sha":sha(payload),"test_certificate_sha":cert,"internal_activity_present":label=="after","signature_verified":True}
  assert details["before"]["dex_sha"]==details["after"]["dex_sha"] and details["before"]["test_certificate_sha"]==details["after"]["test_certificate_sha"]
  (output/"build-proof.json").write_text(json.dumps(details,indent=2),encoding="utf-8")
  print("PASS actual trusted APK pair; identical compiled code and test signature, binary manifest absent -> internal exported=false; no permissions",flush=True)
 return details
