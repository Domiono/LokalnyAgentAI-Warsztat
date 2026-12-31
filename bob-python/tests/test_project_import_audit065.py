import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,project_import_audit065 as a
from project_import_fixture065 import TASK,FILES
class Audit(unittest.TestCase):
 def test_real_state(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d)
   for k,v in FILES.items():
    f=root/k;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(v.encode())
   m=Memory(":memory:")
   try:
    state=gui.State(Workspace(root),m,gui.PhotoOnlyModel())
    s=state.action("chat_send",{"text":TASK})["answer"]
    for part in ("braki w widocznym pakiecie: 3","niepotwierdzone zewnętrzne lub inne: 1","niejednoznaczne: 1","main.py:2","src/srcpkg/panel.py:1","pkg/sub/worker.py:1"):self.assertIn(part,s)
    self.assertNotIn("imaginary",s)
    for k,v in FILES.items():self.assertEqual((root/k).read_bytes(),v.encode())
   finally:m.db.close()
 def test_unknown_namespace_binary_and_ambiguous(self):
  paths={"pkg/__init__.py","pkg/x.cpython-311.so","pkg/ns/value.py","src/pkg/__init__.py"}
  self.assertEqual(a.resolve(paths,"f.py","pkg.x")[0],"ambiguous")
  paths.remove("src/pkg/__init__.py")
  for mod in ("pkg.x","pkg.ns","notknown.missing"):self.assertEqual(a.resolve(paths,"f.py",mod)[0],"unknown")
  self.assertEqual(a.resolve(paths,"f.py",".x")[0],"unknown")
 def test_relative_package_boundaries(self):
  paths={"pkg/__init__.py","pkg/sub/__init__.py","pkg/local.py","pkg/sub/a.py"}
  self.assertEqual(a.resolve(paths,"pkg/sub/a.py","..local")[0],"found")
  self.assertEqual(a.resolve(paths,"pkg/sub/a.py","...outside")[0],"unknown")
 def test_continued_strings_held(self):
  body="s = \"text"+chr(92)+"\nfrom pkg.fake import x\n"
  c,issues=a.inspect({"pkg/__init__.py","fake.py"},{"fake.py":body})
  self.assertEqual(c["missing"],0);self.assertEqual(c["limited"],1)
