import tempfile,unittest,io,zipfile,base64,hashlib
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
from recovery_copy051 import requested
class RecoveryCopy(unittest.TestCase):
 def test_private_export_even_after_unconfirmed_write_and_outside_edit(self):
  with tempfile.TemporaryDirectory() as d:
   base=Path(d);root=base/"project";root.mkdir();f=root/"script.py";original=b"def enabled(x):\r\n    return bool(x)\r\n";f.write_bytes(original)
   m=Memory(base/"private.db");s=State(Workspace(root),m,PhotoOnlyModel())
   key=s.w.propose("script.py","def enabled(x):\n    return x == 'true'\n")["proposal"]
   with patch("agent.os.replace",side_effect=OSError("I/O failure")):
    with self.assertRaises(OSError):s.action("apply",{"id":key})
   outside=b"# outside editor\n";f.write_bytes(outside)
   r=s.action("chat_send",{"text":"Pobierz kopię ostatniej poprawki"})
   self.assertEqual(f.read_bytes(),outside)
   with zipfile.ZipFile(io.BytesIO(base64.b64decode(r["recovery_copy"]["data"]))) as z:
    self.assertEqual(set(z.namelist()),{"oryginal.txt","DO-ODZYSKANIA.txt"})
    self.assertEqual(z.read("oryginal.txt"),original)
    info=z.read("DO-ODZYSKANIA.txt").decode();self.assertIn("niepotwierdzony",info);self.assertIn(hashlib.sha256(original).hexdigest(),info);self.assertNotIn(str(root),info)
   self.assertNotIn(r["recovery_copy"]["data"],str(s.chat.history(context_only=True)))
   self.assertEqual(m.db.execute("SELECT original FROM last_local_edit").fetchone()[0],original)
   other=base/"other";other.mkdir();t=State(Workspace(other),m,PhotoOnlyModel())
   r=t.action("chat_send",{"text":"Pobierz kopię ostatniej poprawki"});self.assertNotIn("recovery_copy",r);self.assertIn("innego projektu",r["answer"]);m.db.close()
 def test_never_infer_export(self):
  self.assertTrue(requested("Zapisz kopię odzyskiwania."))
  self.assertFalse(requested("Napisz artykuł jak pobrać kopię ostatniej poprawki"))
