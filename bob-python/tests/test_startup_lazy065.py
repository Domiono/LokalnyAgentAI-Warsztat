"""Actual Windows launcher route with synthetic RAM monitor and real child process."""
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import launch,gui,managed_engine
from engine_lazy_fixture065 import Client

class TestStartupLazy(unittest.TestCase):
    def test_launcher_opens_during_ram_shortage_then_recovers(self):
        old=dict(os.environ)
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);engine=root/"fixture.exe";engine.write_bytes(b"fixture")
            model=root/"bielik-15b-chat.gguf";model.write_bytes(b"fixture")
            project=root/"project";project.mkdir()
            (project/"note.txt").write_text("qa",encoding="utf-8")
            free=[512*1024**2];procs=[];state_seen=[]
            real=managed_engine.ManagedEngine
            def spawn(command,**kwargs):
                p=subprocess.Popen([sys.executable,"-c","import time; time.sleep(120)"],**kwargs)
                procs.append(p);return p
            def serve(state):
                state_seen.append(state)
                try:
                    self.assertFalse(state.agent.model.is_ready())
                    self.assertEqual(len(procs),0)
                    self.assertIn("uruchomię automatycznie",state.chat.send("Czy działa model?")["answer"])
                    self.assertIn("200 bar = 20 MPa",state.chat.send("Przelicz 200 bar na MPa")["answer"])
                    self.assertEqual(len(procs),0)
                    with self.assertRaisesRegex(ValueError,"RAM-u"):
                        state.chat.send("Cześć co słychać?")
                    self.assertEqual(len(procs),0)
                    self.assertIn("200 bar = 20 MPa",state.chat.send("Przelicz 200 bar na MPa")["answer"])
                    free[0]=6*1024**3
                    self.assertEqual(state.chat.send("Cześć co słychać?")["answer"],"QA odpowiedź rozmowy.")
                    self.assertEqual(len(procs),1)
                    self.assertTrue(state.agent.model.is_ready())
                    return 77
                finally:state.m.db.close()
            args=["launch.py","--gui","--engine",str(engine),"--model",str(model),"--project",str(project)]
            try:
                # The launcher itself constructs the real state and then invokes
                # this disposable entrypoint harness in lieu of a browser.
                class SyntheticManager(real):
                    def __init__(self,*args,**kwargs):
                        super().__init__(*args,**kwargs,ram=lambda:free[0],spawn=spawn,health=lambda p,k:True,client=lambda p:Client(),logdir=root)
                with patch.object(sys,"argv",args),patch.object(Path,"home",return_value=root),patch.object(managed_engine,"ManagedEngine",SyntheticManager),patch.object(gui,"serve",side_effect=serve):
                    self.assertEqual(launch.main(),77)
                self.assertEqual(len(state_seen),1)
                self.assertIsNotNone(procs[0].poll())
            finally:os.environ.clear();os.environ.update(old)
if __name__=="__main__":unittest.main()
