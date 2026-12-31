import io,json,os,subprocess,tempfile,unittest,zipfile
from pathlib import Path
import native_timer069 as t
from native_timer_fixture069 import PRESETS
import docx_program069 as d
class TestNativeTimer069(unittest.TestCase):
 def test_named_schemas_are_distinct(self):
  self.assertNotEqual(t.package_for(PRESETS[0]),t.package_for(PRESETS[1]))
  for spec in [[],*PRESETS]:
   raw=t.source_archive(spec)
   self.assertEqual(t.source_presets(raw),spec)
   self.assertTrue(t.valid_archive(raw,t.anchor(raw,"source_ready")))
 def test_invalid_bounds_and_duplicate_presets(self):
  for spec in [[{"label":"A","seconds":0}],[{"label":"A","seconds":86401}],[{"label":"A","seconds":True}],[{"label":"<html>","seconds":1}],[{"label":"Stoper","seconds":1}],[{"label":"a","seconds":1},{"label":"A","seconds":2}],[{"label":"A ","seconds":1}],[{"label":"A","seconds":1,"cmd":"x"}]]:
   with self.assertRaises(ValueError):t.source_archive(spec)
 def test_tampering(self):
  raw=t.source_archive(PRESETS[0]);out=io.BytesIO()
  with zipfile.ZipFile(io.BytesIO(raw)) as z,zipfile.ZipFile(out,"w") as w:
   for n in z.namelist():w.writestr(n,z.read(n)+(b" " if n.endswith("TimerRules.java") else b""))
  self.assertIsNone(t.source_presets(out.getvalue()))
  self.assertFalse(t.valid_archive(raw,t.anchor(out.getvalue(),"source_ready")))
 @unittest.skipUnless(d.toolchain(),"local trusted SDK/JDK unavailable")
 def test_two_real_signed_packages(self):
  for spec in PRESETS:
   src=t.source_archive(spec);raw=t.build_archive(src);a=t.anchor(raw,"apk_ready",src);apk=t.verified_apk(raw,a);self.assertIsNotNone(apk)
   with zipfile.ZipFile(io.BytesIO(apk)) as z:self.assertEqual(z.read("assets/spec.json"),t.schema(spec))
   self.assertFalse(t.valid_archive(raw,t.anchor(raw,"source_ready")))
 @unittest.skipUnless(d.toolchain(),"local trusted JDK unavailable")
 def test_real_java_monotonic_state(self):
  with tempfile.TemporaryDirectory() as tmp:
   p=Path(tmp);s=p/"TimerRules.java"
   with zipfile.ZipFile(io.BytesIO(t.TEMPLATE)) as z:s.write_bytes(z.read("src/pl/bob/timer/TimerRules.java"))
   (p/"Probe.java").write_text("""
import pl.bob.timer.TimerRules;
public class Probe {static void check(boolean x){if(!x)throw new AssertionError();}
 public static void main(String[] args){
  TimerRules t=new TimerRules(62000);t.start(1000);check(t.display(2600,true).equals("00:01:01"));check(t.elapsed(2600)==1600);
  t.pause(6750);check(t.elapsed(99999)==5750);t.start(20000);check(t.elapsed(22250)==8000);
  TimerRules r=new TimerRules(62000);r.restore(8000,22250,true,30000,true);check(r.elapsed(30000)==15750);check(r.display(30000,true).equals("00:00:47"));
  r.restore(8000,22250,true,50,false);check(!r.running&&r.elapsed(100000)==8000);
  r.restore(8000,22250,true,50,true);check(!r.running&&r.elapsed(100000)==8000);
  t.reset();check(t.display(99999,true).equals("00:01:02"));t.start(1000);check(t.display(64000,true).equals("00:00:00"));check(t.elapsed(64000)==62000);
  TimerRules stop=new TimerRules(TimerRules.MAX);stop.start(300); check(stop.display(3700230,false).equals("01:01:39"));stop.pause(3800);check(stop.display(900000,false).equals("00:00:03"));
  System.out.println("PASS 12 independent monotonic time assertions");
 }}
""",encoding="utf-8")
   java=d.toolchain()["java"]
   for cmd in [[java,"-m","jdk.compiler/com.sun.tools.javac.Main","-proc:none","-encoding","UTF-8","-d",str(p),str(s),str(p/"Probe.java")],[java,"-cp",str(p),"Probe"]]:
    r=subprocess.run(cmd,capture_output=True,timeout=60);self.assertEqual(r.returncode,0,r.stderr.decode(errors="replace"))
   self.assertIn(b"PASS 12 independent",r.stdout)
