import tempfile,unittest
from pathlib import Path
import gui,project_audit052 as a
from agent import Workspace,Memory
class NoModel:
 def complete(self,*args):raise AssertionError
class NaturalAudit(unittest.TestCase):
 def test_routes(self):
  for text in ("Czy w projekcie są błędy składniowe?","Sprawdź, czy w plikach projektu są błędy składni","Możesz sprawdzić, czy w moim projekcie są błędy składniowe?"):
   self.assertEqual(a.command(text),("syntax",),text)
  for text in ("Czy w projekcie są duplikaty plików?","Sprawdź, czy w moim projekcie są powtarzające się pliki","Znajdź identyczne pliki w projekcie"):
   self.assertEqual(a.command(text),("duplicates",),text)
  for text in ("Usuń identyczne pliki w projekcie","Czy potrafisz sprawdzić, czy w projekcie są błędy składni?","Czy w projekcie są błędy podczas uruchamiania?","Napraw, czy w projekcie są błędy składniowe"):
   self.assertIsNone(a.command(text),text)
 def test_actual_local_routes(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);files={"a.json":b'{"x":1}',"b.json":b'{"x":1}',"bad.json":b'{bad'}
   for k,v in files.items():(root/k).write_bytes(v)
   m=Memory(":memory:");s=gui.State(Workspace(root),m,NoModel())
   self.assertIn("błędy: 1",s.action("chat_send",{"text":"Czy w projekcie są błędy składniowe?"})["answer"])
   self.assertIn("Grupy identyczne: 1",s.action("chat_send",{"text":"Czy w projekcie są duplikaty plików?"})["answer"])
   self.assertEqual({k:(root/k).read_bytes() for k in files},files);m.db.close()
if __name__=="__main__":unittest.main()
