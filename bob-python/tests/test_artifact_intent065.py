import tempfile,unittest,hashlib,io,zipfile,struct,zlib,wave
from pathlib import Path
from glb_bounds_fixture059 import fixture
import gui
from agent import Workspace,Memory
import artifact_intent065 as a
class NoModel:
    def complete(self,*arg):raise AssertionError
from artifact_intent_fixture065 import FILES
class ArtifactIntent(unittest.TestCase):
    def setUp(self):
        self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
        for n,b in FILES.items():(self.root/n).write_bytes(b)
        self.m=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.m,NoModel())
    def tearDown(self):
        self.m.db.close();self.t.cleanup()
    def send(self,t):return self.state.action("chat_send",{"text":t})["answer"]
    def test_natural_questions(self):
        for text,expected in [
            ("Czy w ustawienia.json powtarzają się klucze?","Powtórzone klucze w tych samych obiektach JSON: 1."),
            ("Czy w pliku dane.csv są wiersze z różną liczbą kolumn?","rekordy o innej liczbie kolumn 1"),
            ("Jakie wymiary ma obraz.png.","PNG: 320 × 200 pikseli"),
            ("Czy audio.wav ma przesterowania?","próbki na granicy zakresu 2"),
            ("Czy result.zip ma ryzykowne ścieżki?","ścieżki ryzykowne 1"),
            ("Jaka jest suma kontrolna pliku dane.csv?","SHA-256"),
            ("Jakie wymiary ma bounds.glb i ile ma trójkątów?","GLB: potwierdzone wymiary prymitywów")
        ]:
            with self.subTest(text=text):self.assertIn(expected,self.send(text))
        self.assertEqual({n:(self.root/n).read_bytes() for n in FILES},FILES)
    def test_disambiguation(self):
        self.assertIn("Wybierz 1",self.send("Jaki rozmiar ma bounds.glb?"))
        self.assertIn("GLB: potwierdzone wymiary",self.send("1"))
        self.assertIn("Wybierz 1",self.send("Jaki rozmiar ma bounds.glb?"))
        self.assertIn("GLB 2.0:",self.send("2"))
    def test_scope_and_nonrequests(self):
        for text in ("Czy możesz usunąć obraz.png?", "Czy obraz.png i drugi.png mają takie same wymiary?",
                     "Powiedz jaką ma rozdzielczość https://example.com/obraz.png?", "Jaki rozmiar ma obraz.png i wyslij go", "Zmien rozmiar obraz.png"):
            self.assertIsNone(a.request(text))
        self.assertEqual(self.send("Jakie wymiary ma ../obraz.png?"),a.BAD)
        self.assertEqual(a.choice("1",{"kind":"artifact_intent065","path":"bounds.glb","project":"other"},"x"),("",(),False))
