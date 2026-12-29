import tempfile,unittest
from pathlib import Path
from agent import Workspace
from python_imports052 import request,run,report
class ImportAuditTests(unittest.TestCase):
 def test_candidate_files_not_installed_claim(self):
  with tempfile.TemporaryDirectory() as d:
   r=Path(d);(r/'sub').mkdir();(r/'sub'/'helper.py').write_text('raise RuntimeError("never import")')
   (r/'rootmod.py').write_text('raise RuntimeError("never import")')
   src='import rootmod\nfrom .helper import f\nimport otherlib\n# import ignored\ndef f():\n    import nested\n'
   (r/'sub'/'main.py').write_text(src)
   ans=run(Workspace(r),'sub/main.py')
   self.assertIn("Jawne importy Python: 3; lokalne kandydaty 2; niepotwierdzone 1",ans);self.assertNotIn("import ignored",ans);self.assertNotIn("nested",ans)
   self.assertIn("sub/helper.py",ans);self.assertIn("Brak pliku nie oznacza",ans);self.assertEqual((r/'sub'/'main.py').read_text(),src)
 def test_unsupported(self):
  self.assertIn("Kontrola ograniczona",report('"""\nimport misleading\n"""','main.py',lambda p:False))
  self.assertEqual(request("Sprawdź importy w pliku a.py"),"a.py")
