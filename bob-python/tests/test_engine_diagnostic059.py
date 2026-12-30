from pathlib import Path
import tempfile
import unittest
import os
from unittest.mock import patch,Mock
import engine_diagnostic059 as d
from managed_engine import ManagedEngine


class EngineDiagnostic(unittest.TestCase):
    def test_limit_no_echo(self):
        with tempfile.TemporaryDirectory() as td:
            p=Path(td)/"test.log"
            self.assertEqual(d.hint(p),d.GENERIC)
            for s,want in [("out of memory",d.RAM),("std::bad_alloc",d.RAM),
                           ("cannot allocate memory",d.RAM),("invalid magic",d.CORRUPT),
                           ("Address already in use",d.CONFLICT),("unknown",d.GENERIC)]:
                p.write_bytes(b"invalid gguf"+b"\x80"*50000+b"PRIVATE_QA "+s.encode()+b" do not copy")
                self.assertEqual(d.hint(p),want)
                self.assertNotIn("PRIVATE_QA",d.hint(p))

    def test_manager_never_passes_runtime_text_back(self):
        with tempfile.TemporaryDirectory() as td,patch.dict(os.environ,{}):
            root=Path(td)
            exe=root/"test-cpu"
            weights=root/"fixture.gguf"
            exe.write_bytes(b"")
            weights.write_bytes(b"QA")
            def launch(cmd,stdout,**kwargs):
                stdout.write("PRIVATE_QA failed to allocate 1122334455")
                stdout.flush()
                return Mock(poll=lambda:1)
            engine=ManagedEngine(exe,weights,ram=lambda:8*2**30,spawn=launch,logdir=root)
            with self.assertRaises(ValueError) as error:
                engine.ensure()
            self.assertEqual(str(error.exception),"Silnik zakończył działanie. "+d.RAM)
            self.assertNotIn("LOCAL_AGENT_API_KEY",os.environ)
            self.assertIsNone(engine.proc)
