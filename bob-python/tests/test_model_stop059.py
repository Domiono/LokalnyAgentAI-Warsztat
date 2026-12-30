import tempfile
import threading
import unittest
from unittest.mock import Mock, patch
from pathlib import Path

import model_stop059 as stop
from agent import Workspace, Memory
from gui import State
from managed_engine import ManagedEngine


class FakeProcess:
    def __init__(self):
        self.stopped = threading.Event()
        self.calls = 0

    def poll(self):
        return 0 if self.stopped.is_set() else None

    def terminate(self):
        self.calls += 1
        self.stopped.set()

    def kill(self):
        self.terminate()


class TestGenerationStop(unittest.TestCase):
    def setUp(self):
        self.process = FakeProcess()
        self.client = Mock()
        self.engine = Mock(spec=ManagedEngine)
        self.engine.active = self.engine.preferred = Path("trial.gguf")
        self.engine.proc = self.process
        self.engine.ensure.return_value = self.client
        self.events = []
        self.leave = threading.Event()

    def observe(self):
        return stop.observe(self.events.append, self.leave.is_set)

    def test_isolated_stream_and_no_watcher_without_gui(self):
        with stop.generation(self.engine) as output:
            self.assertIs(output, self.engine)
        self.engine.ensure.assert_not_called()
        self.leave.set()
        with self.observe(), self.assertRaises(stop.Cancelled) as caught:
            with stop.generation(self.engine):
                self.assertTrue(self.process.stopped.wait(3))
                raise ConnectionResetError("local server exited")
        self.assertEqual(str(caught.exception), stop.MESSAGE)
        self.engine.stop.assert_called_once_with()
        self.assertEqual(self.process.calls, 1)
        self.assertFalse(any(t.name == "bob-generation-stop" for t in threading.enumerate()))
        self.assertEqual(self.events,[{"model_active":True}])

    def test_race_at_publication(self):
        with self.observe(), self.assertRaises(stop.Cancelled):
            with stop.generation(self.engine):
                self.leave.set()
        self.engine.stop.assert_called_once()

    def test_late_click_does_not_close_completed_response(self):
        for _ in range(50):
            with self.observe(), stop.generation(self.engine) as output:
                self.assertIs(output, self.client)
            self.leave.set()
            self.leave.clear()
        self.assertEqual(self.events, [{"model_active":True},{"model_active":False}] * 50)
        self.assertFalse(self.process.stopped.is_set())
        self.engine.stop.assert_not_called()

    def test_replacement_process_protected(self):
        replacement = FakeProcess()
        with self.observe(), self.assertRaises(stop.Cancelled) as caught:
            with stop.generation(self.engine):
                self.engine.proc = replacement
                self.leave.set()
        self.engine.stop.assert_not_called()
        self.assertFalse(replacement.stopped.is_set())
        self.assertEqual(str(caught.exception),stop.UNCERTAIN)

    def test_scope_and_error(self):
        self.engine.active = Path("temporary_coding.gguf")
        with self.observe(), stop.generation(self.engine):
            self.leave.set()
        self.assertEqual(self.events,[])
        self.leave.clear()
        self.engine.active = self.engine.preferred
        with self.observe(), self.assertRaisesRegex(ValueError,"bad input"):
            with stop.generation(self.engine):
                raise ValueError("bad input")
        self.assertEqual(self.events,[{"model_active":True},{"model_active":False}])
        self.assertFalse(self.process.stopped.is_set())

    def test_restart_failure_is_not_reported_as_freed(self):
        self.engine.stop.side_effect=ValueError("not gone")
        with self.observe(), self.assertRaises(stop.Cancelled) as caught:
            with stop.generation(self.engine):
                self.leave.set()
        self.assertEqual(str(caught.exception),stop.UNCERTAIN)

    def test_cancelled_turn_visible_but_excluded_from_generation(self):
        with tempfile.TemporaryDirectory() as td, patch.object(Path,"home",return_value=Path(td)):
            for iteration in range(2):
                mem=Memory(str(Path(td)/"test.db"))
                try:
                    state=State(Workspace(td),mem,self.engine,False)
                    if iteration==0:
                        state.chat.add("user","first")
                        state.chat.add("assistant","complete")
                        state.chat.add("user","cancelled")
                        state.chat.result(stop.MESSAGE,anchor={"kind":"interrupted_generation"})
                        state.chat.add("user","next")
                    self.assertEqual([r["content"] for r in state.chat.history(context_only=True)],
                                     ["first","complete","next"])
                    self.assertEqual([r["content"] for r in state.chat.history()],
                                     ["first","complete","cancelled",stop.MESSAGE,"next"])
                finally:
                    mem.db.close()
