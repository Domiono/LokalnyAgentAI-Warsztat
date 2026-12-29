import unittest,tempfile
from unittest.mock import patch
import gui,public_web,web_search,research
from agent import Workspace,Memory
class NoModel:
    def complete(self,*a):raise AssertionError("Unexpected local inference")
class TestNaturalResearch(unittest.TestCase):
    def test_wrappers_existing_routes(self):
        for text,expected in [
            ("Chcę się dowiedzieć, co to jest fotosynteza?","fotosynteza"),
            ("Chciałbym wiedzieć, jak działa silnik elektryczny?","silnik elektryczny"),
            ("Czy wiesz, kiedy wynaleziono telefon?","wynaleziono telefon"),
            ("Czy mógłbyś mi powiedzieć, czym jest grawitacja?","grawitacja"),
            ("Możesz mi powiedzieć, co to jest fotosynteza?","fotosynteza"),
            ("Chciałabym się dowiedzieć: co to jest energia?","energia")]:
            self.assertEqual(research.query(text),expected,text)
    def test_private_context_excluded(self):
        for text in ["Chcę się dowiedzieć, gdzie mieszka Jan Kowalski","Czy wiesz, co to jest mój token?","Chciałbym wiedzieć, ile mam pieniędzy","Czy wiesz, jak działa mój plik?","Czy wiesz, jak działa C:/prywatny.py","Chciałbym wiedzieć, jak działa bob","Chcę się dowiedzieć, co to jest rentmor.pl","Możesz mi powiedzieć, gdzie mieszka Adam","Chcę się dowiedzieć, napisz bajkę","Czy wiesz, co to jest hasło?"]:
            self.assertIsNone(research.query(text),text)
    def test_actual_routing_and_read(self):
        with tempfile.TemporaryDirectory() as d:
            m=Memory(":memory:");state=gui.State(Workspace(d),m,NoModel())
            urls=["https://example.org/a","https://example.net/b"]
            search={"provider":"Synthetic public fixture","links":[{"url":x} for x in urls]}
            with patch.object(web_search,"search",return_value=search) as find,patch.object(public_web,"read_url",side_effect=lambda u:public_web.extract(b"<title>Fotosynteza</title><p>Fotosynteza przeksztalca energie swiatla na energie chemiczna.</p>",u)) as read:
                r=state.action("chat_send",{"text":"Chcę się dowiedzieć, co to jest fotosynteza?"})
                self.assertEqual(find.call_args.args[0],"fotosynteza");self.assertEqual(read.call_count,2);self.assertEqual(r["history"][-1]["sources"],urls)
            m.db.close()
if __name__=="__main__":unittest.main()
