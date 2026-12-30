import base64,tempfile,unittest
from pathlib import Path
from csv_chart_fixture060 import FILES
from csv_chart060 import build,request,BAD
from png_alpha056 import decode
from agent import Workspace,Memory
from gui import State
from test_photo_reopen054 import NoModel
class TestCSVChart(unittest.TestCase):
 def test_bars(self):
    png,a=build(FILES["finanse.csv"],"kwota","kategoria")
    self.assertIn("5 grup, 6 poprawnych rekordów; razem 1650",a);self.assertIn("nieliczbowe 1",a);self.assertIn("Wynik częściowy",a)
    w,h,ch,pix,_,_=decode(png)
    self.assertEqual((w,h,ch),(640,222,3))
    def pixel(x,y):return tuple(pix[(y*w+x)*ch:(y*w+x)*ch+3])
    pos=(53,191,169);neg=(232,116,117)
    self.assertEqual([x for x in range(w) if pixel(x,56)==pos],list(range(234,488)))
    self.assertEqual([x for x in range(w) if pixel(x,90)==pos],list(range(234,370)))
    self.assertEqual([x for x in range(w) if pixel(x,158)==neg],list(range(200,234)))
    self.assertEqual([x for x in range(w) if pixel(x,192)==neg],list(range(158,234)))
    z,_=build(FILES["zero.csv"],"kwota","kategoria");self.assertNotEqual(z,png)
 def test_held(self):
    with self.assertRaises(ValueError):build(FILES["many.csv"],"kwota","kategoria")
    with self.assertRaises(ValueError):build(FILES["protected.csv"],"token","kategoria")
    self.assertIsNone(request("Usuń wykres kolumny kwota według kolumny kategoria w pliku finanse.csv"))
 def test_chat(self):
    with tempfile.TemporaryDirectory() as t:
        d=Path(t)
        for k,b in FILES.items():(d/k).write_bytes(b.encode())
        state=State(Workspace(d),Memory(":memory:"),NoModel());self.addCleanup(state.m.db.close)
        r=state.chat.send("Zrób wykres kolumny kwota według kolumny kategoria w pliku finanse.csv")
        self.assertIn("Wykres słupkowy rzeczywistych sum",r["answer"]);self.assertIn("Naprawy: -450",r["answer"]);self.assertTrue(base64.b64decode(r["photo_image"]).startswith(b"\x89PNG"))
        r=state.chat.send("Zrób wykres kolumny kwota według kolumny kategoria w pliku many.csv");self.assertEqual(r["answer"],BAD);self.assertNotIn("photo_image",r)
        self.assertEqual({k:(d/k).read_bytes() for k in FILES},{k:b.encode() for k,b in FILES.items()})
