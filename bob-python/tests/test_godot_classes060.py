import tempfile,unittest
from pathlib import Path
from classes_fixture060 import FILES
from godot_classes060 import report,run,requested
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
class TestClasses(unittest.TestCase):
 def test_conflicts(self):
    paths=[k for k in FILES if k.endswith(".gd")];r=report(FILES["project.godot"],paths,lambda p:FILES[p].encode(),False)
    for x in ("sprawdzone skrypty 5","deklaracje class_name 4","włączone autoload 1","Powtórzone nazwy klas: 1","zbieżne z autoload: 1","pominięte skrypty: 1","PlayerController: first.gd, sub/second.gd","GlobalData i autoload","Zakres niepełny"):
        self.assertIn(x,r)
    self.assertNotIn("NotGlobal i autoload",r)
 def test_negative(self):
    r=report("[autoload]\n",["a.gd","b.gd"],lambda p: b'extends Node\n# class_name Fake\n',False)
    self.assertIn("Powtórzone nazwy klas: 0",r)
    self.assertNotIn("Zakres niepełny",r)
    self.assertFalse(requested("Usuń duplikaty klas Godot"))
 def test_chat(self):
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        for n,s in FILES.items():
            f=d/n;f.parent.mkdir(parents=True,exist_ok=True);f.write_text(s,encoding="utf-8")
        (d/".hidden").mkdir();(d/".hidden"/"noise.gd").write_text("class_name PlayerController")
        state=State(Workspace(d),Memory(":memory:"),NoModel());self.addCleanup(state.m.db.close)
        r=state.chat.send("Sprawdź konflikty globalnych klas Godot")["answer"]
        self.assertIn("PlayerController: first.gd, sub/second.gd",r);self.assertNotIn(".hidden",r)
        self.assertEqual({p:(d/p).read_text() for p in FILES},FILES)
