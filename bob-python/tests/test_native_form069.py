import os,io,zipfile,tempfile,shutil,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
import native_form069 as f,docx_program069 as d
from native_form_fixture069 import *
class NativeForm(unittest.TestCase):
 def test_different_schema_exact_source_and_package(self):
  raw=f.source_archive(FIELDS);b=f.source_archive(FIELDS2)
  self.assertEqual(f.source_fields(raw),FIELDS);self.assertEqual(f.source_fields(b),FIELDS2)
  self.assertNotEqual(f.package_for(FIELDS),f.package_for(FIELDS2))
  self.assertTrue(f.valid_archive(raw,f.anchor(raw,"source_ready")))
  self.assertFalse(f.valid_archive(raw,d.anchor(raw,"source_ready")))
  self.assertFalse(f.valid_archive(b,f.anchor(raw,"source_ready")))
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   self.assertNotIn(b"uses-permission",z.read("AndroidManifest.xml"))
   self.assertIn(b'android:allowBackup="false"',z.read("AndroidManifest.xml"))
 def test_invalid_or_tampered_schema_held(self):
  for body in ("Nazwa tekst,Nazwa liczba","PESEL tekst","Token tekst","<script> tekst","A nieznany"):
   with self.assertRaises(ValueError):f.parse_fields(body)
  raw=f.source_archive(FIELDS)
  out=io.BytesIO()
  with zipfile.ZipFile(io.BytesIO(raw)) as z,zipfile.ZipFile(out,"w") as w:
   for n in z.namelist():w.writestr(n,z.read(n)+(b"// changed" if n.endswith(".java") else b""))
  self.assertIsNone(f.source_fields(out.getvalue()))
  from app_build069 import build_verified
  with self.assertRaises(ValueError):build_verified(out.getvalue(),f.NAMES,f.package_for(FIELDS),f.KIND,"Bob-Form",{})
 def test_missing_toolchain(self):
  with patch.dict(os.environ,{"ANDROID_HOME":"","ANDROID_SDK_ROOT":""}):
   with self.assertRaises(FileNotFoundError):f.build_archive(f.source_archive(FIELDS))
 @unittest.skipUnless(d.toolchain_status() or shutil.which("java"),"Requires local JDK")
 def test_actual_jvm_validation_csv(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);source=f.static()["src/pl/bob/form/FormRules.java"];(root/"FormRules.java").write_bytes(source)
   code='''import java.util.*;import pl.bob.form.FormRules;public class Check { public static void main(String[] args)throws Exception{
    for(String[] r:new String[][]{{"2026-02-31","data"},{"abc","liczba"},{"","tekst"}}){try{FormRules.value(r[0],r[1]);throw new AssertionError();}catch(IllegalArgumentException expected){}}
    List<String> labels=Arrays.asList("Nazwa","Ilosc","Data wpisu"),types=Arrays.asList("tekst","liczba","data");
    List<List<String>> rows=Arrays.asList(Arrays.asList("=2+2","-2,5","2026-12-30"),Arrays.asList("Kot","7","2026-12-31"));
    System.out.write(FormRules.csv(labels,types,rows).getBytes(java.nio.charset.StandardCharsets.UTF_8));}}'''
   (root/"Check.java").write_text(code,encoding="utf-8")
   # Use the same confirmed JDK as the actual APK builder. Windows CI sets
   # JAVA_HOME explicitly; a bare PATH java may be a different installation.
   tc=d.toolchain()
   java=str(tc["java"]) if tc else shutil.which("java")
   self.assertIsNotNone(java)
   result=subprocess.run([java,"-m","jdk.compiler/com.sun.tools.javac.Main","-encoding","UTF-8","-proc:none","-d",td,str(root/"FormRules.java"),str(root/"Check.java")],capture_output=True,timeout=60)
   self.assertEqual(result.returncode,0,result.stderr.decode("utf-8",errors="replace")+"\n"+result.stdout.decode("utf-8",errors="replace"))
   result=subprocess.run([java,"-cp",td,"Check"],capture_output=True,timeout=20)
   self.assertEqual(result.returncode,0,result.stderr.decode("utf-8",errors="replace"))
   self.assertEqual(result.stdout,CSV)
 def test_actual_offline_build_when_toolchain_explicit(self):
  if not d.toolchain_status():self.skipTest("No configured offline SDK")
  for fields in (FIELDS,FIELDS2):
   src=f.source_archive(fields);raw=f.build_archive(src);a=f.anchor(raw,"apk_ready",src);app=f.verified_apk(raw,a)
   self.assertIsInstance(app,bytes);self.assertFalse(f.valid_archive(raw,d.anchor(raw,"apk_ready")))
   with zipfile.ZipFile(io.BytesIO(app)) as z:self.assertEqual(z.read("assets/fields.json"),f.schema(fields))
