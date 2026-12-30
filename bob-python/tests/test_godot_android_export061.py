import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,godot_android_export061 as g
from godot_android_export_fixture061 import FILES,CFG,BAD
class NoModel:
 def complete(self,*a):raise AssertionError
class Export(unittest.TestCase):
 def test_parse(self):
  r=g.report(CFG.decode())
  for s in ("Presety eksportu Android Godot: 2","Preset 1: ARM64 tak","Pakiet: org.bob.fixture; kod wersji: 61; Gradle: tak; INTERNET: tak","Preset 2: ARM64 nie","Wszystkie cztery architektury jawnie wyłączone","nie potwierdzam zgodności urządzenia"):
   self.assertIn(s,r)
  self.assertNotIn("SYNTHETIC_IGNORED_FIELD",r);self.assertNotIn("Preset 0:",r)
  with self.assertRaises(ValueError):g.report(BAD.decode())
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for n,b in FILES.items():(d/n).write_bytes(b)
   m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    r=s.action('chat_send',{'text':'Sprawdź eksport Android w Godot'})['answer'];self.assertIn("Wszystkie cztery architektury jawnie wyłączone",r)
    self.assertEqual(FILES,{n:(d/n).read_bytes() for n in FILES})
    (d/'export_presets.cfg').write_bytes(BAD)
    r=s.action('chat_send',{'text':'Sprawdź eksport Android w Godot'})['answer'];self.assertIn("Nie potwierdziłem konfiguracji",r)
    self.assertEqual((d/'export_presets.cfg').read_bytes(),BAD)
   finally:m.db.close()
