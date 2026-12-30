from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory,Workspace
from gui import State
import godot_performance059 as g

SOURCE=('; controlled example\r\nconfig_version=5\r\n\r\n[application]\r\nconfig/name="PRIVATE;[physics]"\r\n'
        'run/max_fps=0 ; no cap\r\nrun/max_fps.mobile=30\r\nrun/max_fps.android=45\r\n'
        '[display]\r\nwindow/size/viewport_width=1280\r\nwindow/size/viewport_height=720\r\n'
        '[physics]\r\ncommon/physics_ticks_per_second=90\r\ncommon/max_physics_steps_per_frame=3')
DIRECT="Sprawdź wydajność projektu Godot"
OTHER="A przy 29 FPS?"
FOLLOW="A rozdzielczość?"


class GodotQuestion(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        home=patch.object(Path,"home",return_value=Path(td.name))
        home.start()
        self.addCleanup(home.stop)
        self.root=Path(td.name)
        self.config=self.root/"project.godot"
        self.config.write_bytes(SOURCE.encode())
        self.mem=Memory(":memory:")
        self.addCleanup(self.mem.db.close)
        self.state=State(Workspace(td.name),self.mem,object())
        self.send=lambda message:self.state.chat.send(message)["answer"]

    def test_scoped_intents(self):
        a={"kind":"project_read","scope":g.SCOPE}
        for s in ["Proszę sprawdź ustawienia wydajności Godota!",DIRECT,"Bob, sprawdz wydajnosc projektu godot"]:
            self.assertEqual(g.request(s,None),("all",0,False))
        for s in ["Jaki mam limit FPS w projekcie?", "Jaki mam limit fps w Godocie?"]:
            self.assertEqual(g.request(s,None),("fps",0,False))
        for s in ["A fizyka?",OTHER,FOLLOW]:
            self.assertIsNone(g.request(s,None))
            self.assertIsNone(g.request(s,{"kind":"project_read"}))
            self.assertTrue(g.request(s,a)[2])
        for s in ["Zmień limit FPS w Godocie", "Nie "+DIRECT, "A przy 0 FPS?", "A przy 1000 FPS?",
                  "A przy 2 FPS i wyślij to", "Ile osiągnę FPS?","Pokaz ustawienia Godota"]:
            self.assertIsNone(g.request(s,a))

    def test_real_chat(self):
        with patch("public_web.read_url",side_effect=AssertionError):
            text=self.send(DIRECT)
            self.assertIn("0 (bez limitu w tym polu)",text)
            self.assertIn("Limit FPS (mobile): 30 [project.godot:7]",text)
            self.assertIn("Limit FPS (android): 45 [project.godot:8]",text)
            self.assertIn("Kroki fizyki na sekundę (baza): 90 [project.godot:13]",text)
            self.assertNotIn("PRIVATE",text)
            answer=self.send(FOLLOW)
            self.assertIn("1280 [project.godot:10]",answer)
            self.assertNotIn("Kroki",answer)
            self.assertIn("Za mały limit",self.send(OTHER))
            self.assertIn("Limit wystarcza",self.send("A przy 30 FPS?"))
            self.assertIn("do 2 kroków",self.send("Czy projekt Godot nadąży z fizyką przy 60 FPS?"))
        self.assertEqual(self.config.read_bytes(),SOURCE.encode())
        self.assertFalse(self.state.w.pending)
        self.assertNotIn("PRIVATE","\n".join(self.mem.db.iterdump()))

    def test_stale_both_file_and_project(self):
        self.send(DIRECT)
        self.config.write_bytes(SOURCE.replace("\r\n","\n").encode())
        self.assertEqual(self.send(OTHER),g.STALE)
        self.send(DIRECT)
        folder=self.root/"other"
        folder.mkdir()
        (folder/self.config.name).write_bytes(self.config.read_bytes())
        self.state.w=Workspace(folder)
        self.assertEqual(self.send(FOLLOW),g.STALE)

    def test_different_second_read(self):
        with patch.object(g,"read",side_effect=[SOURCE,SOURCE+"\n"]):
            self.assertEqual(self.send(DIRECT),g.STALE)

    def test_invalid_or_partial(self):
        for bad in ["","[physics]",SOURCE+"\x00",SOURCE+"\r;test",SOURCE+'\nfoo="bad',
                    SOURCE+"\ncommon/physics_ticks_per_second=30",SOURCE+"\ncommon/physics_ticks_per_second.android=5.0",
                    SOURCE.replace("=90","=0"),SOURCE.replace("=90","=-1"),SOURCE.replace("=90","=090"),
                    SOURCE.replace("=90","=910000000"),SOURCE.replace("version=5","version=4"),SOURCE+'\ntest='+"["*65,
                    SOURCE+"\nkey=PackedStringArray(",";"+("A"*80000)+"\n"+SOURCE]:
            with self.assertRaises(ValueError):g.declarations(bad)
        self.config.write_bytes(b"\x91")
        self.assertEqual(self.send(DIRECT),g.BAD)
        self.config.unlink()
        self.assertEqual(self.send(DIRECT),g.BAD)

    def test_missing_and_conditional(self):
        self.config.write_bytes(b"config_version=5\n[application]\nrun/max_fps=50\n")
        self.assertIn("brak wpisu",self.send(DIRECT))
        self.assertIn("Nie wyliczę",self.send(OTHER))
        for tag in ["android","windows","mobile","desktop","mobile.debug","private_feature_059"]:
            self.config.write_bytes((SOURCE+"\ncommon/physics_ticks_per_second."+tag+"=61\n").encode())
            self.assertNotIn("private_feature_059",self.send(DIRECT))
            self.assertIn("Nie wyliczę",self.send(OTHER))

    def test_separates_composite_values(self):
        data=g.declarations("\ufeff"+SOURCE+'\n[input]\nfoo={\n"events": [\n"[physics]",\n"common/physics_ticks_per_second=33",\n"semi;colon"\n]\n}\n')
        self.assertEqual(data,g.declarations(SOURCE))
        for ticks in [1,2,30,59,60,90,120,240,1000,123456]:
            for limit in [1,2,3,7,10]:
                for fps in [1,29,30,45,59,60,120,999]:
                    data=({(g.TICKS,""):(ticks,1),(g.STEPS,""):(limit,2)},set())
                    answer=g.report(data,"physics",fps)
                    self.assertEqual("Za mały limit" in answer,ticks>fps*limit)
