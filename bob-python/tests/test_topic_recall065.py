import tempfile,unittest
from agent import Workspace,Memory
import gui,topic_recall065 as a
class NoModel:
    def complete(self,*arg):raise AssertionError
class TopicRecall(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.m=Memory(":memory:");self.state=gui.State(Workspace(self.t.name),self.m,NoModel())
    def tearDown(self):
        self.m.db.close();self.t.cleanup()
    def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
    def test_topic_and_open(self):
        p="Silniki elektryczne mają akumulatory."
        self.send("Tekst do redakcji: "+p)
        self.send("Tekst do redakcji: Ogród ma kwiaty.")
        self.assertIn(p,self.send("Wróćmy do tematu silników elektrycznych"))
        self.assertEqual(self.send("Otwórz przypomniany tekst"),p)
        self.assertEqual(self.send('W tekście zamień "akumulatory" na "baterie"'),p.replace("akumulatory","baterie"))
    def test_ambiguity_explicit_selection(self):
        p="Silniki elektryczne są ciche.";q="Silniki elektryczne wymagają baterii."
        self.send("Tekst do redakcji: "+p);self.send("Tekst do redakcji: "+q)
        self.assertIn("kilka rozmów",self.send("Przypomnij rozmowę o silnikach elektrycznych"))
        self.assertIn(p,self.send("2"))
        self.assertEqual(self.send("Otwórz przypomniany tekst"),p)
    def test_reset_and_tool_result_held(self):
        self.send("Tekst do redakcji: Silniki elektryczne są ciche.")
        self.state.chat.db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)")
        self.assertEqual(self.send("Wróćmy do tematu silników elektrycznych"),a.MISSING)
        self.state.chat.add("user","Sprawdź dane foka")
        self.state.chat.result("Foka",anchor={"kind":"project_read","project":self.state.chat.project_key()})
        self.assertEqual(self.send("Wróćmy do tematu foka"),a.MISSING)
