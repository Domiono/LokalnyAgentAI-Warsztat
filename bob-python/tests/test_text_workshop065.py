import tempfile,unittest
from pathlib import Path
from agent import Workspace,Memory
import gui,text_workshop065 as a
class NoModel:
    def complete(self,*arg):raise AssertionError
class TextWorkshop(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.m=Memory(":memory:");self.state=gui.State(Workspace(self.t.name),self.m,NoModel())
    def tearDown(self):
        self.m.db.close();self.t.cleanup()
    def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
    def test_exact_and_undo(self):
        start="Jan ma kota. Jan ma psa."
        self.assertEqual(self.send("Tekst do redakcji: "+start),start)
        self.assertEqual(self.send('W tekście zamień "Jan" na "Marek"'),a.MULTI)
        revised="Marek ma kota. Marek ma psa."
        self.assertEqual(self.send('W tekście zamień wszędzie "Jan" na "Marek"'),revised)
        self.assertEqual(self.send('Usuń z tekstu fragment " ma psa."'),"Marek ma kota. Marek")
        self.assertEqual(self.send("Cofnij zmianę tekstu"),revised)
        self.assertEqual(self.send("Cofnij zmianę tekstu"),start)
    def test_paragraph_and_append(self):
        start="Akapit A.\n\nAkapit B.\n\nAkapit C."
        self.assertEqual(self.send("Tekst do redakcji: "+start),start)
        self.assertEqual(self.send("Usuń z tekstu akapit 2"),"Akapit A.\n\nAkapit C.")
        self.assertEqual(self.send('Dodaj na końcu tekstu "Koniec."'),"Akapit A.\n\nAkapit C.\n\nKoniec.")
    def test_exact_and_no_context(self):
        self.assertEqual(self.send('W tekście zamień "A" na "B"'),a.HOLD)
        self.send("Tekst do redakcji: ABC abc.")
        self.assertEqual(self.send('W tekście zamień "abc" na "XYZ"'),"ABC XYZ.")
        self.assertEqual(self.send('W tekście zamień "nie ma" na "B"'),a.BAD)
        self.assertEqual(self.send('W tekście zamień "ABC" na "DEF"'),"DEF XYZ.")
    def test_sensitive_and_reset(self):
        self.assertFalse(a.valid("haslo: abcd"))
        with self.assertRaises(ValueError):self.send("Tekst do redakcji: haslo: abcd")
        self.send("Tekst do redakcji: Dobry dzień.")
        self.state.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        self.assertEqual(self.send('W tekście zamień "Dobry" na "Miły"'),a.HOLD)
