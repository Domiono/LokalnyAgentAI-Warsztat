import os,io,zipfile,tempfile,shutil,subprocess,unittest
from pathlib import Path
from unittest.mock import patch
import native_calc069 as c,docx_program069 as d,native_form069 as f
from native_calc_fixture069 import *
class NativeCalc(unittest.TestCase):
 def test_different_formulas_exact_source_and_package(self):
  raw=c.source_archive(FORMULA1);b=c.source_archive(FORMULA2)
  self.assertEqual(c.source_spec(raw),SPECS[0]);self.assertEqual(c.source_spec(b),SPECS[1])
  self.assertNotEqual(c.package_for(SPECS[0]),c.package_for(SPECS[1]))
  self.assertTrue(c.valid_archive(raw,c.anchor(raw,"source_ready")));self.assertFalse(c.valid_archive(raw,d.anchor(raw,"source_ready")))
  self.assertFalse(c.valid_archive(b,c.anchor(raw,"source_ready")));self.assertFalse(c.valid_archive(raw,f.anchor(raw,"source_ready")))
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   self.assertNotIn(b"uses-permission",z.read("AndroidManifest.xml"));self.assertIn(b'android:allowBackup="false"',z.read("AndroidManifest.xml"))
 def test_invalid_or_tampered_schema_held(self):
  for formula in ("a+window","a+fetch","a +","a / 0.0000001","a + (b","a + b; eval(c)","5","a b"):
   with self.assertRaises(ValueError):c.parse_formula(formula)
  raw=c.source_archive(FORMULA1);out=io.BytesIO()
  with zipfile.ZipFile(io.BytesIO(raw)) as z,zipfile.ZipFile(out,"w") as w:
   for n in z.namelist():w.writestr(n,z.read(n)+(b"// changed" if n.endswith(".java") else b""))
  self.assertIsNone(c.source_spec(out.getvalue()))
  from app_build069 import build_verified
  with self.assertRaises(ValueError):build_verified(out.getvalue(),c.NAMES,c.package_for(SPECS[0]),c.KIND,"Bob-Calc",{})
 def test_missing_toolchain(self):
  with patch.dict(os.environ,{"ANDROID_HOME":"","ANDROID_SDK_ROOT":""}):
   with self.assertRaises(FileNotFoundError):c.build_archive(c.source_archive(FORMULA1))
 @unittest.skipUnless(d.toolchain_status() or shutil.which("java"),"Requires local JDK")
 def test_actual_jvm_decimal_results_errors(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);(root/"CalcRules.java").write_bytes(c.static()["src/pl/bob/calc/CalcRules.java"])
   code='''import java.util.*;import pl.bob.calc.CalcRules;public class Check { public static void main(String[] args)throws Exception{
    List<String> vars=Arrays.asList(args[0].split(",",-1));List<String[]> ops=new ArrayList<>();for(int i=1;i<args.length;i++){ops.add(args[i].split(":",-1));}
    try{System.out.write(CalcRules.calculate(vars,ops).getBytes(java.nio.charset.StandardCharsets.UTF_8));}catch(IllegalArgumentException e){System.out.write(e.getMessage().getBytes(java.nio.charset.StandardCharsets.UTF_8));System.exit(7);}
   }}'''
   # Separate values by semicolon because a decimal comma is valid data.
   code=code.replace('split(",",-1)','split(";",-1)')
   (root/"Check.java").write_text(code,encoding="utf-8")
   tc=d.toolchain();java=str(tc["java"]) if tc else shutil.which("java")
   p=subprocess.run([java,"-m","jdk.compiler/com.sun.tools.javac.Main","-encoding","UTF-8","-proc:none","-d",td,str(root/"CalcRules.java"),str(root/"Check.java")],capture_output=True,timeout=60)
   self.assertEqual(p.returncode,0,p.stderr.decode("utf-8",errors="replace"))
   def run(formula,values):
    spec=c.parse_formula(formula);args=[java,"-cp",td,"Check",";".join(values),*[k+":"+v for k,v in spec["ops"]]]
    return subprocess.run(args,capture_output=True,timeout=20)
   for formula,values,expected in CASES:
    p=run(formula,values);self.assertEqual(p.returncode,0,p.stderr);self.assertEqual(p.stdout.decode(),expected)
   for formula,values,expected in ((FORMULA2,["10","2","0"],"Nie można dzielić przez zero"),(FORMULA1,["999999999999","999999999999","1"],"poza zakresem"),(FORMULA1,["abc","2","3"],"Uzupełnij")):
    p=run(formula,values);self.assertEqual(p.returncode,7);self.assertIn(expected,p.stdout.decode())
 def test_actual_offline_build_when_toolchain_explicit(self):
  if not d.toolchain_status():self.skipTest("No configured offline SDK")
  for spec in SPECS:
   source=c.source_archive(spec);raw=c.build_archive(source);a=c.anchor(raw,"apk_ready",source);app=c.verified_apk(raw,a)
   self.assertIsInstance(app,bytes);self.assertFalse(c.valid_archive(raw,d.anchor(raw,"apk_ready")))
   with zipfile.ZipFile(io.BytesIO(app)) as z:self.assertEqual(z.read("assets/spec.json"),c.schema(spec))
