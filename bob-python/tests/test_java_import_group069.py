import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,project_group,java_import_group069 as g
from java_import_group_fixture069 import *
from docx_program069 import toolchain
class TestJavaGraph(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,b in FILES.items():p=self.root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,gui.PhotoOnlyModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def unchanged(self,skip=()):
  for n,b in FILES.items():
   if n not in skip:self.assertEqual((self.root/n).read_bytes(),b,n)
 def proposal(self):
  a=self.send(GOAL);self.assertIn("W 2 plikach Java",a);self.assertIn("jedną grupę",a);self.assertEqual(len(self.state.w.groups),1);self.assertFalse(self.state.w.pending);self.unchanged();return next(iter(self.state.w.groups))
 def test_actual_natural_group_stale_and_approved(self):
  a=self.send(READ);self.assertIn("W 2 plikach Java",a);self.assertFalse(self.state.w.groups)
  key=self.proposal();p=self.root/TARGET;p.write_bytes(FILES[TARGET]+b"// drift\n")
  with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":key})
  self.unchanged([TARGET]);p.write_bytes(FILES[TARGET])
  a=self.state.action("apply",{"id":key})["answer"];self.assertIn("Po zapisie",a)
  self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},{**FILES,**EXPECTED})
 def test_actual_late_stale_rollback(self):
  key=self.proposal();target=self.root/TARGET
  original=project_group.os.replace;changed=False
  def race(a,b):
   nonlocal changed
   original(a,b)
   if Path(b).name=="Basket.java" and not changed:
    changed=True;target.write_bytes(FILES[TARGET]+b"// postwrite drift\n")
  with patch.object(project_group.os,"replace",side_effect=race):
   with self.assertRaisesRegex(ValueError,"zakres projektu"):self.state.action("apply",{"id":key})
  self.assertTrue(changed);self.unchanged([TARGET])
 def test_ambiguity_and_unknown_external(self):
  s={n:b.decode() for n,b in FILES.items()}
  alt=TARGET.replace("/pricing/","/other/");s[alt]=s[TARGET].replace(".pricing;",".other;")
  with self.assertRaises(ValueError):g.inspect(s)
  s={n:b.decode() for n,b in FILES.items()};p=next(iter(EXPECTED));s[p]=s[p].replace("public class","import com.external.X;\npublic class")
  with self.assertRaises(ValueError):g.inspect(s)
  s={n:b.decode() for n,b in FILES.items()};s[p]=s[p].replace("import pl.checkout.old.Rate;","import static pl.checkout.old.Rate.value;")
  with self.assertRaises(ValueError):g.inspect(s)
  s={n:b.decode() for n,b in FILES.items()};s[p]=s[p].replace("public class","@UnknownProcessor public class")
  with self.assertRaises(ValueError):g.inspect(s)
 def test_no_toolchain_static_does_not_claim_compile(self):
  with patch("docx_program069.toolchain",return_value=None):
   a=self.send(GOAL)
   self.assertIn("Nie potwierdziłem kompilacji",a)
   key=next(iter(self.state.w.groups));a=self.state.action("apply",{"id":key})["answer"]
   self.assertIn("kompilacja niepotwierdzona",a)
   self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},{**FILES,**EXPECTED})
 def test_held_three_callers_without_compiler(self):
  s={n:b.decode() for n,b in ALT.items()};a=g.inspect(s);self.assertEqual(len(a[3]),3);self.assertEqual({k:v.encode() for k,v in a[3].items()},ALT_EXPECTED)
  self.assertIsNone(g.inspect({**s,**a[3]}))
 @unittest.skipUnless(toolchain(),"local trusted SDK/JDK unavailable")
 def test_actual_compiler_before_partial_after_two_projects(self):
  for files,expected in [(FILES,EXPECTED),(ALT,ALT_EXPECTED)]:
   s={n:b.decode() for n,b in files.items()};a=g.inspect(s)
   self.assertEqual({p:v.encode() for p,v in a[3].items()},expected)
   diagnostic=[];self.assertIs(g.compile_copy(s,diagnostics=diagnostic),False,diagnostic);self.assertIn("compiler.err.",diagnostic[-1]["stderr"])
   for p,v in a[3].items():self.assertIs(g.compile_copy({**s,p:v},diagnostics=diagnostic),False,diagnostic)
   self.assertIs(g.compile_copy({**s,**a[3]},diagnostics=diagnostic),True,diagnostic)
   print("PASS compiler diagnostics (synthetic):",diagnostic,flush=True)
 def test_launcher_failure_is_not_source_failure(self):
  import subprocess
  s={n:b.decode() for n,b in FILES.items()};probe={"java":"/invalid/java","android":"/invalid/android.jar"};diagnostic=[]
  with patch.object(g.subprocess,"run",return_value=subprocess.CompletedProcess([],1,stderr=b"Unrecognized option: -m\nError: Could not create the Java Virtual Machine.")):
   with self.assertRaises(ValueError):g.compile_copy(s,tc=probe,diagnostics=diagnostic)
  self.assertIn("Unrecognized option",diagnostic[0]["stderr"])
