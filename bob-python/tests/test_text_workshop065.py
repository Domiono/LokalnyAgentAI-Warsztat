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
    def test_ui_full_undo_chain_with_equal_content_distinct_versions(self):
        start="Jan ma kota. Jan ma psa."
        revised="Marek ma kota. Marek ma psa."
        appended=revised+"\n\nKoniec."
        self.assertEqual(self.send("Tekst do redakcji: "+start),start)
        self.assertEqual(self.send('W tekscie zamien "Jan" na "Marek"'),a.MULTI)
        self.assertEqual(self.send('W tekscie zamien wszedzie "Jan" na "Marek"'),revised)
        first=self.state.chat.last_anchor()["draft_version065"]
        self.assertEqual(self.send('Dodaj na koncu tekstu "Koniec."'),appended)
        self.assertEqual(self.send("Usun z tekstu akapit 2"),revised)
        self.assertNotEqual(first,self.state.chat.last_anchor()["draft_version065"])
        # Exact Windows/Android UI chain from failure. The newly deleted
        # paragraph produces the same digest, but must not be used as ancestor.
        self.assertEqual(self.send("Cofnij zmiane tekstu"),appended)
        self.assertEqual(self.send("Cofnij zmiane tekstu"),revised)
        self.assertEqual(first,self.state.chat.last_anchor()["draft_version065"])
        self.assertEqual(self.send("Cofnij zmiane tekstu"),start)
        self.assertEqual(self.send("Cofnij zmiane tekstu"),a.NO_UNDO)
    def test_legacy_digest_only_ambiguous_lineage_held(self):
        body="ABC"
        digest=a.digest(body)
        old={"kind":"writing","draft_digest065":digest}
        conflict={**old,"previous_digest065":a.digest("ABD")}
        self.assertIsNone(a.lookup([(body,old),(body,conflict)],digest))
        self.assertEqual(a.lookup([(body,old),(body,old)],digest),(body,old))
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
