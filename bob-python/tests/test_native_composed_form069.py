import io,subprocess,tempfile,unittest,zipfile
from pathlib import Path
import native_composed_form069 as c,native_form069 as f,native_calc069 as k,docx_program069 as d
from native_composed_form_fixture069 import SPECS,CSV
class TestComposedForm(unittest.TestCase):
 def test_different_compositions_exact_existing_modules(self):
  self.assertNotEqual(c.package_for(SPECS[0]),c.package_for(SPECS[1]))
  self.assertEqual(SPECS[0]["bindings"],[1,2]);self.assertEqual(SPECS[1]["bindings"],[2,1])
  for spec in SPECS:
   raw=c.source_archive(spec);self.assertEqual(c.source_spec(raw),spec);self.assertTrue(c.valid_archive(raw,c.anchor(raw,"source_ready")))
   with zipfile.ZipFile(io.BytesIO(raw)) as z:
    self.assertEqual(z.read(c.FORM_RULES),f.static()[c.FORM_RULES]);self.assertEqual(z.read(c.CALC_RULES),k.static()[c.CALC_RULES])
 def test_type_and_binding_guard(self):
  fields=f.parse_fields("Nazwa tekst, Ilosc liczba")
  for result,formula in [("Wynik","nazwa + 2"),("Wynik","nieznana + 2"),("Ilosc","ilosc + 2"),("PESEL","ilosc + 2")]:
   with self.assertRaises(ValueError):c.make_spec(fields,result,formula)
  with self.assertRaises(ValueError):c.make_spec(f.parse_fields("Liczba sztuk liczba, Liczba_sztuk liczba"),"Wynik","liczba_sztuk + 1")
  with self.assertRaises(ValueError):c.source_archive({**SPECS[0],"bindings":[2,1]})
  with self.assertRaises(ValueError):c.source_archive({**SPECS[0],"bindings":[True,2]})
 def test_reject_modified_source(self):
  raw=c.source_archive(SPECS[0]);out=io.BytesIO()
  with zipfile.ZipFile(io.BytesIO(raw)) as z,zipfile.ZipFile(out,"w") as w:
   for n in z.namelist():w.writestr(n,z.read(n)+(b" " if n==c.CALC_RULES else b""))
  self.assertIsNone(c.source_spec(out.getvalue()));self.assertFalse(c.valid_archive(raw,c.anchor(out.getvalue(),"source_ready")))
 @unittest.skipUnless(d.toolchain(),"local trusted SDK/JDK unavailable")
 def test_two_real_signed_apks(self):
  for spec in SPECS:
   source=c.source_archive(spec);raw=c.build_archive(source);apk=c.verified_apk(raw,c.anchor(raw,"apk_ready",source));self.assertIsNotNone(apk)
   with zipfile.ZipFile(io.BytesIO(apk)) as z:self.assertEqual(z.read("assets/spec.json"),c.schema(spec))
 @unittest.skipUnless(d.toolchain(),"local trusted JDK unavailable")
 def test_actual_jvm_composed_records_csv(self):
  with tempfile.TemporaryDirectory() as td:
   p=Path(td);files=[]
   for n,b in c.static().items():
    if n.endswith(("CalculatedFormRules.java","FormRules.java","CalcRules.java")):
     q=p/Path(n).name;q.write_bytes(b);files.append(q)
   probe=p/"Probe.java";probe.write_text("""
import java.util.*;import java.nio.charset.StandardCharsets;import pl.bob.ledger.CalculatedFormRules;
public class Probe{
 static void check(boolean b){if(!b)throw new AssertionError();}
 static List<String> a(String... v){return Arrays.asList(v);}
 static List<String[]> ops(String op){return Arrays.asList(new String[]{"v","0"},new String[]{"v","1"},new String[]{"o",op});}
 public static void main(String[] args){
  List<String> types=a("tekst","liczba","liczba");List<Integer> binding=Arrays.asList(1,2);
  List<String> r1=CalculatedFormRules.row(a("=2+2","12,5","3"),types,binding,ops("*"));
  List<String> r2=CalculatedFormRules.row(a("Kot","7","2"),types,binding,ops("*"));
  check(r1.equals(a("=2+2","12.5","3","37.5")));check(r2.equals(a("Kot","7","2","14")));
  check(CalculatedFormRules.restore(r1,types,binding,ops("*")).equals(r1));
  try{CalculatedFormRules.restore(a("Kot","7","2","15"),types,binding,ops("*"));throw new AssertionError();}catch(IllegalArgumentException ok){}
  List<Integer> reverse=Arrays.asList(2,1);
  check(CalculatedFormRules.row(a("X","3","1"),types,reverse,ops("/")).equals(a("X","3","1","0.333333")));
  try{CalculatedFormRules.row(a("X","0","1"),types,reverse,ops("/"));throw new AssertionError();}catch(IllegalArgumentException ok){}
  try{CalculatedFormRules.row(a("X","3","1"),types,Arrays.asList(0,1),ops("*"));throw new AssertionError();}catch(IllegalArgumentException ok){}
  try{CalculatedFormRules.row(a("X","999999999999","9"),types,binding,ops("*"));throw new AssertionError();}catch(IllegalArgumentException ok){}
  System.out.print(Base64.getEncoder().encodeToString(CalculatedFormRules.csv(a("Nazwa","Stawka","Dni"),types,"Kwota",binding,ops("*"),Arrays.asList(r1,r2)).getBytes(StandardCharsets.UTF_8)));
 }}
""",encoding="utf-8")
   java=d.toolchain()["java"]
   for cmd in [[java,"-m","jdk.compiler/com.sun.tools.javac.Main","-proc:none","-encoding","UTF-8","-d",str(p),*map(str,files),str(probe)],[java,"-cp",str(p),"Probe"]]:
    r=subprocess.run(cmd,capture_output=True,timeout=60);self.assertEqual(r.returncode,0,r.stderr.decode(errors="replace"))
   import base64
   self.assertEqual(base64.b64decode(r.stdout),CSV)
