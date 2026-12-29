import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui
class SaveReceipt(unittest.TestCase):
 def test_save_receipt_survives_history_and_readback(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);p=root/"settings.py";p.write_text("def enabled(value):\n    return bool(value)\n")
   m=Memory(":memory:");s=gui.State(Workspace(root),m,gui.PhotoOnlyModel())
   r=s.action("chat_send",{"text":"Błąd ustawień: tekst false włącza opcję zamiast ją wyłączać, tekst true ma ją włączać. Popraw to, nie zapisuj."})
   key=r["proposals"][0]["id"];expected=s.w.pending[key]["text"]
   result=s.action("apply",{"id":key})
   self.assertEqual(p.read_bytes(),expected.encode());self.assertIn("Ponownie odczytałem plik",result["answer"]);self.assertIn("Nie uruchamiałem projektu",result["history"][-1]["content"]);self.assertFalse(s.w.pending)
   m.db.close()
 def test_changed_after_replace_does_not_confirm(self):
  with tempfile.TemporaryDirectory() as d:
   import os
   p=Path(d)/"sample.txt";p.write_text("before")
   w=Workspace(d);key=w.propose("sample.txt","after")["proposal"]
   real=os.replace
   def replaced(a,b):
    real(a,b);Path(b).write_text("concurrent")
   with patch("agent.os.replace",side_effect=replaced):
    with self.assertRaisesRegex(ValueError,"Nie potwierdzono zapisu"):w.apply(key)
   self.assertIn(key,w.pending);self.assertEqual(p.read_text(),"concurrent")
