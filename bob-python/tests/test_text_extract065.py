import tempfile,unittest
from agent import Workspace,Memory
import gui,text_extract065 as a
from text_extract_fixture065 import SOURCE
class NoModel:
    def complete(self,*arg):raise AssertionError
class TextExtract(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.m=Memory(":memory:");self.state=gui.State(Workspace(self.t.name),self.m,NoModel())
    def tearDown(self):
        self.m.db.close();self.t.cleanup()
    def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
    def test_summary_original_only_and_followup(self):
        self.send("Tekst do redakcji: "+SOURCE)
        result=self.send("Streść ten tekst w 2 zdaniach")
        chosen=[x[2:] for x in result.splitlines() if x.startswith("• ")]
        self.assertEqual(len(chosen),2)
        self.assertTrue(all(x in a.sentences(SOURCE) for x in chosen))
        self.assertTrue(any("Silniki elektryczne" in x for x in chosen))
        self.assertEqual(self.send('W tekście zamień "Dom" na "Budynek"'),SOURCE.replace("Dom","Budynek"))
    def test_topic_and_hold(self):
        self.send("Tekst do redakcji: "+SOURCE)
        r=self.send("Wybierz zdania o silnikach elektrycznych z tekstu")
        self.assertIn("Silniki elektryczne wykorzystują energię.",r)
        self.assertIn("Silniki elektryczne wymagają akumulatora.",r)
        self.assertNotIn("Dom ma okna.",r)
        self.assertEqual(self.send("Pokaż zdania o pogodzie z tekstu"),a.BAD)
    def test_abbreviations_and_context(self):
        self.assertEqual(a.sentences("Dr. Kowalski ma wynik 2.5. To jest test."),["Dr. Kowalski ma wynik 2.5.","To jest test."])
        self.assertIsNone(a.request("Streść plik secret.txt"))
        self.assertIn("Nie ma aktualnego tekstu",self.send("Streść ten tekst"))
