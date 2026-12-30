import tempfile,unittest
from pathlib import Path
from preloads_fixture060 import FILES
from godot_preloads060 import scan,report,run,requested
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
class TestPreloads(unittest.TestCase):
 def test_scan(self):
    self.assertEqual(scan(FILES["first.gd"]),({"sub/second.gd"},False))
    self.assertEqual(scan(FILES["ok.gd"]),(set(),False))
    self.assertEqual(scan('var a = preload("res://a.gd")'),(set(),True))
    with self.assertRaises(ValueError):scan(FILES["held.gd"])
    self.assertFalse(requested("Usuń cykle preload Godot"))
 def test_empty(self):
    self.assertIn("grupy cykli skryptów 0",report({"x.gd":set()},False,0))
    self.assertIn("Zakres niepełny",report({"x.gd":{"outside.gd"}},False,0))
 def test_chat(self):
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        for n,s in FILES.items():
            f=d/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s,encoding="utf-8")
        (d/".hidden").mkdir();(d/".hidden"/"noise.gd").write_text('const SelfRef := preload("res://.hidden/noise.gd")')
        state=State(Workspace(d),Memory(":memory:"),NoModel());self.addCleanup(state.m.db.close)
        r=state.chat.send("Sprawdź cykle zależności skryptów Godot")["answer"]
        for x in ("sprawdzone 5","lokalne powiązania preload/extends 3","grupy cykli skryptów 2","poza zakresem 1","pominięte 1","first.gd, sub/second.gd","self.gd","Zakres niepełny"):self.assertIn(x,r)
        self.assertNotIn(".hidden",r);self.assertEqual({p:(d/p).read_text() for p in FILES},FILES)
