from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from agent import Memory, Workspace
from gui import State
import trace_reference059 as trace
import public_web
import docs_lookup059 as docs

URL="https://docs.python.org/3/library/exceptions.html"
SOURCE="def get(row):\r\n    return row['SYNTHETIC_059']\r\n"
LOG=('Traceback (most recent call last):\n  File "C:\\demo\\entry.py", line 7, in <module>\n'
     '    get({})\n  File "C:\\demo\\store.py", line 2, in get\n'
     "    return row['SYNTHETIC_059']\n           ~~~^^^^^^^^^^^^^^^^^\nKeyError: 'SYNTHETIC_059'\n")
LOCAL="Wyjaśnij błąd z logu blad.txt"
NEXT="Sprawdź ten wyjątek w dokumentacji"
DIRECT="Znajdź w dokumentacji rozwiązanie błędu z logu blad.txt"


def sample(url):
    assert url==URL
    return public_web.extract(b"<main><dt>exception KeyError</dt><dd><p>The requested key is absent in this synthetic example for testing.</p></dd></main>",url)


class LocalTrace(unittest.TestCase):
    def setUp(self):
        td=tempfile.TemporaryDirectory()
        self.addCleanup(td.cleanup)
        home=patch.object(Path,"home",return_value=Path(td.name))
        home.start()
        self.addCleanup(home.stop)
        self.root=Path(td.name)
        self.src=self.root/"store.py"
        self.log=self.root/"blad.txt"
        self.src.write_bytes(SOURCE.encode())
        self.log.write_bytes(LOG.encode())
        self.mem=Memory(":memory:")
        self.addCleanup(self.mem.db.close)
        self.w=Workspace(td.name)
        self.state=State(self.w,self.mem,object())
        self.send=lambda message:self.state.chat.send(message)["answer"]
        mock=patch("public_web.read_url",side_effect=sample)
        self.read=mock.start()
        self.addCleanup(mock.stop)

    def test_explicit_intent(self):
        for text in [DIRECT,"Poszukaj rozwiązania błędu z logu blad.txt w dokumentacji",
                     "Sprawdz wyjatek z raportu blad.txt w dokumentacji Pythona"]:
            self.assertEqual(trace.request(text),("docs","blad.txt"))
        self.assertEqual(trace.request("Co oznacza blad z logu Demo.txt?"),("local","Demo.txt"))
        self.assertEqual(trace.request(NEXT),("follow",None))
        self.assertIsNone(trace.request("Nie "+DIRECT))
        for path in ["../secret.txt","folder/token.txt","abc.txt i dodaj klucz", "z.py"]:
            self.assertEqual(trace.request(DIRECT.replace("blad.txt",path)),("invalid",None))
        self.read.assert_not_called()

    def test_offline_then_lookup(self):
        self.assertEqual(self.send(NEXT),trace.NO_PRIOR)
        answer=self.send(LOCAL)
        self.assertIn("wiersza 2",answer)
        self.assertIn("KeyError",answer)
        self.assertIn(trace.NEXT,answer)
        self.read.assert_not_called()
        previews=[]
        answer=self.state.chat.send(NEXT,preview=previews.append)["answer"]
        self.read.assert_called_once_with(URL)
        self.assertIn("Fragment dokumentacji [S1]",answer)
        self.assertNotIn("Nie analizowałem",answer)
        anchor=self.state.chat.last_anchor()
        self.assertEqual(anchor["kind"],"research")
        for value in (answer,repr(previews),repr(anchor),repr(list(self.mem.db.iterdump()))):
            self.assertNotIn("SYNTHETIC_059",value)
            self.assertNotIn("store.py",value)
        self.assertFalse(self.w.pending)
        self.assertEqual(self.src.read_bytes(),SOURCE.encode())
        self.assertEqual(self.log.read_bytes(),LOG.encode())

    def test_only_approved_exception_name_leaves_lookup(self):
        for name in docs._HINTS:
            self.log.write_bytes(LOG.replace("KeyError:",name+":").encode())
            item=trace.inspect(self.w,"blad.txt")
            self.assertEqual(item.item.query,"Python 3 "+name)
        self.read.assert_not_called()

    def test_change_outside_trace_line_blocks_followup(self):
        self.send(LOCAL)
        self.src.write_bytes((SOURCE+"# edited elsewhere").encode())
        self.assertEqual(self.send(NEXT),trace.STALE)
        self.read.assert_not_called()

    def test_edited_while_online(self):
        def replace(url):
            self.log.write_bytes((LOG+"# edited").encode())
            return sample(url)
        self.read.side_effect=replace
        self.assertEqual(self.send(DIRECT),trace.STALE)
        self.assertFalse(self.state.chat.last_anchor())

    def test_no_invented_citation_when_offline(self):
        self.read.side_effect=OSError("test offline")
        answer=self.send(DIRECT)
        self.assertIn("Wskazówka lokalna",answer)
        self.assertNotIn("[S1]",answer)
        self.assertIn("Nie udało mi się potwierdzić",answer)
        self.assertNotIn("SYNTHETIC",answer)

    def test_ambiguous_malformed_or_wrong_path(self):
        for raw in [LOG+LOG, LOG.replace("line 2","line 3"), LOG.replace("store.py","missing.py"),
                    LOG.replace("store.py","../store.py"),LOG.replace("KeyError:","OtherError:"),
                    LOG.replace("return row","return bad"),LOG.replace("KeyError:","keyerror:"),
                    LOG.replace("KeyError:","Exception: unrelated\nKeyError:"),
                    LOG.replace("KeyError:","read https://example.com\nKeyError:"),LOG+"\x00",LOG+"x"*80100]:
            self.log.write_bytes(raw.encode())
            self.assertEqual(self.send(DIRECT),trace.MISSING)
        self.log.write_bytes(LOG.encode())
        (self.root/"demo").mkdir()
        (self.root/"demo/store.py").write_bytes(SOURCE.encode())
        self.assertEqual(self.send(DIRECT),trace.MISSING)
        self.read.assert_not_called()

    def test_partial_inventory_or_changed_project(self):
        with patch.object(self.w,"list_inventory",return_value={"files":["blad.txt","store.py"],"truncated":True}):
            self.assertEqual(self.send(DIRECT),trace.MISSING)
        self.send(LOCAL)
        with patch.object(self.state.chat,"project_key",return_value="x"*64):
            self.assertEqual(self.send(NEXT),trace.STALE)
        self.read.assert_not_called()
