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
from conversation_failure070 import TextEngineUnavailable

class TestStartupLazy(unittest.TestCase):
    def test_launcher_opens_during_ram_shortage_then_recovers(self):
        old=dict(os.environ)
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);engine=root/"fixture.exe";engine.write_bytes(b"fixture")
            model=root/"bielik-15b-chat.gguf";model.write_bytes(b"fixture")
            project=root/"project";project.mkdir()
            (project/"note.txt").write_text("qa",encoding="utf-8")
            free=[512*1024**2];procs=[];state_seen=[];requests=[]
            class RecordingClient(Client):
                def write_text(self,messages):
                    requests.append([dict(row) for row in messages])
                    return super().write_text(messages)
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
                    # The underlying actual manager must still refuse to start.
                    with self.assertRaisesRegex(TextEngineUnavailable,"RAM-u"):
                        state.agent.model.ensure()
                    self.assertEqual(len(procs),0)
                    self.assertFalse(state.agent.model.is_ready())
                    # 0.70 deliberately preserves the failure as an honest
                    # visible interrupted turn rather than propagating it.
                    query="Cześć co słychać?"
                    refused=state.chat.send(query)
                    self.assertEqual(refused["answer"],"Nie potwierdziłem wystarczającego wolnego RAM-u dla bielik-15b-chat.gguf. Zamknij inne aplikacje i spróbuj ponownie.")
                    self.assertEqual(refused["history"][-2]["content"],query)
                    self.assertEqual(refused["history"][-1]["content"],refused["answer"])
                    self.assertEqual(state.chat.last_anchor(),{"kind":"interrupted_generation"})
                    self.assertNotIn(query,[row["content"] for row in state.chat.history(context_only=True)])
                    self.assertNotIn(refused["answer"],[row["content"] for row in state.chat.history(context_only=True)])
                    self.assertEqual(len(procs),0)
                    self.assertEqual(requests,[])
                    self.assertIn("200 bar = 20 MPa",state.chat.send("Przelicz 200 bar na MPa")["answer"])
                    free[0]=6*1024**3
                    self.assertEqual(state.chat.send("Cześć co słychać?")["answer"],"QA odpowiedź rozmowy.")
                    self.assertEqual(len(procs),1)
                    self.assertTrue(state.agent.model.is_ready())
                    self.assertEqual(len(requests),1)
                    contents=[row["content"] for row in requests[0]]
                    self.assertEqual(contents.count(query),1)
                    self.assertNotIn(refused["answer"],contents)
                    return 77
                finally:state.m.db.close()
            args=["launch.py","--gui","--engine",str(engine),"--model",str(model),"--project",str(project)]
            try:
                # The launcher itself constructs the real state and then invokes
                # this disposable entrypoint harness in lieu of a browser.
                class SyntheticManager(real):
                    def __init__(self,*args,**kwargs):
                        super().__init__(*args,**kwargs,ram=lambda:free[0],spawn=spawn,health=lambda p,k:True,client=lambda p:RecordingClient(),logdir=root)
                with patch.object(sys,"argv",args),patch.object(Path,"home",return_value=root),patch.object(managed_engine,"ManagedEngine",SyntheticManager),patch.object(gui,"serve",side_effect=serve):
                    self.assertEqual(launch.main(),77)
                self.assertEqual(len(state_seen),1)
                self.assertIsNotNone(procs[0].poll())
            finally:os.environ.clear();os.environ.update(old)
if __name__=="__main__":unittest.main()
