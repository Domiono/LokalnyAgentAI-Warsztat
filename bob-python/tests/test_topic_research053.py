import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,research,web_search,public_web
class NoModel:
 def complete(self,*a):raise AssertionError
class Topic(unittest.TestCase):
 def test_topic_guard(self):
  for t in ("Z innej beczki, co to jest fotosynteza?","Nowe pytanie: co to jest fotosynteza?","Zmieńmy temat, co to jest fotosynteza?"):
   self.assertTrue(research.new_topic(t));self.assertEqual(research.query(t),"fotosynteza")
  for t in ("Z innej beczki, co to jest moje hasło?","Nowe pytanie: gdzie mieszka Jan Kowalski?","Inne pytanie: napraw kod"):
   self.assertIsNone(research.query(t),t)
 def test_new_public_question_after_private_local_read(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/"main.py").write_text("# private_synthetic_example\nx=1")
   m=Memory(":memory:");s=gui.State(Workspace(root),m,NoModel())
   s.action("chat_send",{"text":"Pokaż plik main.py"})
   self.assertEqual(s.chat.last_anchor()["kind"],"project_read")
   with patch.object(web_search,"search",return_value={"provider":"fixture","links":[{"url":"https://example.org/a"}]}) as find,patch.object(public_web,"read_url",side_effect=lambda u:public_web.extract(b"<title>Fotosynteza</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>",u)):
    r=s.action("chat_send",{"text":"Z innej beczki, co to jest fotosynteza?"})
    self.assertEqual(find.call_args.args,("fotosynteza",));self.assertIn("Sprawdziłem publiczne strony",r["answer"]);self.assertNotIn("private_synthetic_example",r["answer"])
   m.db.close()
if __name__=="__main__":unittest.main()
