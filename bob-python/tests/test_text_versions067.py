import tempfile,unittest
from pathlib import Path
import gui
from agent import Workspace,Memory
import text_versions067 as v
class NoModel:
 def complete(self,*arg):raise AssertionError("no model needed")
class Versions(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
 def tearDown(self):
  self.m.db.close();self.t.cleanup()
 def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
 def test_resume_navigation_preserves_lineage_and_forward(self):
  self.send("Tekst do redakcji: Ala ma kota.")
  self.send('W tekście zamień "kota" na "psa"')
  self.send('Dodaj na końcu tekstu "Koniec."')
  self.send("Możesz przeszukiwać internet")
  self.assertEqual(self.send("Wróć do ostatniego tekstu"),"Ala ma psa.\n\nKoniec.")
  self.assertIn("3. Ala ma psa. Koniec.",self.send("Pokaż wersje tego tekstu"))
  self.assertEqual(self.send("Wróć do wersji tekstu 1"),"Ala ma kota.")
  self.assertIn("3. Ala ma psa. Koniec.",self.send("Pokaż historię wersji tekstu"))
  self.assertEqual(self.send("Przywróć wersję tekstu 3"),"Ala ma psa.\n\nKoniec.")
  self.assertEqual(self.send("Cofnij zmianę tekstu"),"Ala ma psa.")
  self.assertEqual(self.send("Cofnij zmianę tekstu"),"Ala ma kota.")
 def test_unrelated_equal_bytes_and_context_reset(self):
  self.send("Tekst do redakcji: Ala ma kota.")
  self.send('W tekście zamień "kota" na "psa"')
  self.send("Tekst do redakcji: Ala ma kota.")
  r=self.send("Pokaż wersje tekstu");self.assertNotIn("Ala ma psa.",r)
  self.assertEqual(self.send("Wróć do wersji tekstu 3"),v.SELECT)
  self.send("Pokaż wersje tekstu");self.assertEqual(self.send("Wróć do wersji tekstu 1 i usuń plik"),v.SELECT)
  self.state.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
  self.assertEqual(self.send("Pokaż wersje tekstu"),v.MISSING)
 def test_legacy_and_no_list(self):
  self.state.chat.result("Dawny tekst.",anchor={"kind":"writing"})
  self.assertEqual(self.send("Wróć do wersji tekstu 1"),v.SELECT)
  self.assertIn("1. Dawny tekst.",self.send("Pokaż wersje tekstu"))
  self.assertEqual(self.send("Wróć do wersji tekstu 1"),"Dawny tekst.")
  self.assertFalse(list(self.root.iterdir()))
