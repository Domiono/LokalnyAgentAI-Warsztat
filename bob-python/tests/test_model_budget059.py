from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
from managed_engine import ManagedEngine
from model_budget059 import request, summary, handle, GIB, GB, IDLE, RELEASED
from model_profiles import PROFILES,estimated_ram


class TestModelBudget(unittest.TestCase):
    def test_exact_unit_and_decimal_separator(self):
        for text, amount in [("Bob, co uruchomię przy 5 GB RAM?",5*GB),
                             ("Mam 4,25 GiB wolnego RAM-u. ",int(4.25*GIB)),
                             ("Jaki model wybrać na 5GB RAM?",5*GB),
                             ("Mam 4.5 GB RAM, co się zmieści?",4500000000)]:
            self.assertEqual(request(text),("compare",amount))
        self.assertEqual(request("Mam 0 GB RAM"),("invalid",None))
        for t in ["Zwolnij RAM innych aplikacji","nie wyłącz lokalnego modelu",
                  "porównaj modele 3D","Mam 5 GB dysku","Mam -2 GB RAM"]:
            self.assertIsNone(request(t))

    def test_margin_and_live_state(self):
        self.assertIn("5.00 GB (4.66 GiB)",summary(5*GB,True))
        self.assertIn("6.20 GiB, brakuje 1.54 GiB",summary(5*GB,True))
        self.assertIn("Qwen3 4B · rozmowa · ok. 5.40 GiB, brakuje 0.74 GiB",summary(5*GB,True))
        self.assertGreater(estimated_ram(PROFILES["4"].size),5*GB)
        self.assertNotIn("Silnik już pracuje",summary(5*GB,True,True))
        self.assertIn("Silnik już pracuje",summary(5*GB,False,True))
        self.assertIn("Nie odczytałem",summary(None,False))
        v=estimated_ram(PROFILES["code4"].size)
        self.assertIn("6.20 GiB, brakuje <0.01",summary(v-1,True))
        self.assertIn("6.20 GiB, zapas 0.00",summary(v,True))

    def test_chat_no_inference_or_download(self):
        with tempfile.TemporaryDirectory() as d:
            state=State(Workspace(d),Memory(":memory:"),None)
            try:
                with patch("model_budget059.available_windows_ram",side_effect=AssertionError):
                    self.assertIn("Symulacja",state.chat.send("Mam 5 GB RAM")["answer"])
                with patch("model_budget059.available_windows_ram",return_value=5*GIB):
                    self.assertIn("5.00 GiB",state.chat.send("Porównaj modele")["answer"])
                self.assertEqual(IDLE,state.chat.send("Zwolnij model z RAM")["answer"])
                self.assertFalse(list(Path(d).iterdir()))
            finally:
                state.m.db.close()

    def test_release_ownership_and_failed_exit(self):
        class Controlled(ManagedEngine):
            def __init__(self):
                self.preferred="a"
                self.active=self.preferred
                self.calls=0
            def is_ready(self):return self.active is not None
            def stop(self):
                self.calls+=1
                self.active=None
        command=request("Zatrzymaj model rozmowy")
        engine=Controlled()
        engine.active="coder"
        self.assertIn("Nie przerwałem",handle(engine,command))
        self.assertEqual(engine.calls,0)
        engine.active="a"
        with patch.object(engine,"stop",side_effect=OSError):
            self.assertIn("Nie potwierdziłem",handle(engine,command))
        self.assertEqual(handle(engine,command),RELEASED)
        self.assertEqual(handle(engine,command),IDLE)
        self.assertEqual(engine.calls,1)
        self.assertIn("zewnętrznego",handle(object(),command))
