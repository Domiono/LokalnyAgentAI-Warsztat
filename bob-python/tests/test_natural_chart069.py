import tempfile,unittest,base64,struct
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,goal_flow068 as g,natural_chart069 as n
from natural_chart_fixture069 import FILES,STEPS,MUTATIONS
from csv_chart060 import build
class NoModel:
 def complete(self,*arg):raise AssertionError("no model authority")
class Chart(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for k,v in FILES.items():(self.root/k).write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):
  with patch("research.run",side_effect=AssertionError("network")):return self.state.action("chat_send",{"text":q})
 def test_actual_dialogue_and_png(self):
  expected=dict(FILES);saved=None
  for i,(q,frags,path) in enumerate(STEPS):
   for name,raw in MUTATIONS.get(i,{}).items():(self.root/name).write_bytes(raw);expected[name]=raw
   r=self.send(q);a=r["answer"]
   for f in frags:self.assertIn(f,a,(i,q,a))
   if i==0:saved=g.ChatStore(self.state.chat).load()
   else:self.assertEqual(g.ChatStore(self.state.chat).load(),saved)
   if path:
    mark=self.state.chat.last_anchor();self.assertEqual(mark["path"],path);self.assertEqual(mark["sha"],n.sha(expected[path]))
    raw=base64.b64decode(r["photo_image"]);self.assertEqual(raw[:8],b"\x89PNG\r\n\x1a\n");self.assertEqual(struct.unpack(">II",raw[16:24]),(640,120))
    self.assertEqual(raw,build(expected[path].decode(),mark["value"],mark["group"])[0])
    self.assertIn("Pominięte: puste wartości 0, nieliczbowe 0",a);self.assertIn(n.sha(expected[path]),a)
   else:self.assertNotIn("photo_image",r)
  self.assertEqual({name:(self.root/name).read_bytes() for name in FILES},expected)
 def test_ambiguous_context_no_read(self):
  self.send("Sprawdź Sprzedaz.csv i Koszty.csv")
  with patch.object(n,"source",side_effect=AssertionError("ambiguous path must not read")):
   r=self.send("Pokaż mi to na wykresie")
  self.assertIn("Sprzedaz.csv, Koszty.csv",r["answer"]);self.assertNotIn("photo_image",r)
 def test_tampered_context_selection_before_read(self):
  self.send(STEPS[0][0]);self.send(STEPS[1][0]);a=self.state.chat.last_anchor()
  a.update(path="Koszty.csv",sha=n.sha(FILES["Koszty.csv"]),choices=n.candidates(FILES["Koszty.csv"])[1])
  # Simulate corrupted persisted anchor without changing actual earlier user/assistant evidence.
  import json
  with self.state.chat.db:self.state.chat.db.execute("UPDATE chat_anchors SET detail=? WHERE message_id=(SELECT MAX(id) FROM chat_messages)",(json.dumps(a),))
  with patch.object(n,"source",side_effect=AssertionError("tampered target must not read")):
   r=self.send("1")
  self.assertEqual(r["answer"],n.STALE)
 def test_roles_private_or_malformed(self):
  for raw in (b"Id,Kategoria\n1,A\n2,B",b"Email,Kwota\na@example.com,10",b"Kategoria,Kwota\nA,=1+3",b"Kategoria,Kwota\nA,3,7",b"Kwota,kwota,Kategoria\n1,2,A",b"Kategoria,Kwota\nA,3\nB,"):
   with self.assertRaises(ValueError,msg=raw):n.candidates(raw)
  self.assertEqual(n.candidates(b"IdKlienta,Rodzaj,Kwota\n123,A,10\n456,B,20")[1],[["Kwota","Rodzaj",False]])
  self.assertIsNone(n.request("Zrób wykres temperatury",{"kind":"project_read"}))
 def test_single_file_context_and_cancel(self):
  self.assertIn("Podstawowe sprawdzenie pliku Sprzedaz.csv",self.send("Sprawdź plik Sprzedaz.csv")["answer"])
  self.assertIn("Wybierz numer",self.send("Pokaż mi to na wykresie")["answer"])
  self.assertIn("photo_image",self.send("1"))
  self.send("Zrób wykres z Koszty.csv")
  with patch.object(n,"source",side_effect=AssertionError("cancel must not read")):
   self.assertIn("Anulowałem",self.send("Anuluj")["answer"])
 def test_actual_png_pixels(self):
  from natural_chart_fixture069 import verify_image
  r=self.send("Przedstaw Prosta.csv na wykresie");verify_image(base64.b64decode(r["photo_image"]),6,"Prosta.csv")
 def test_old_explicit_chart_preserved(self):
  r=self.send("Zrób wykres sum kolumny Kwota według kolumny Kategoria w pliku Sprzedaz.csv")
  self.assertIn("razem 35",r["answer"]);self.assertIn("photo_image",r);self.assertNotEqual(self.state.chat.last_anchor().get("kind"),n.KEY)
if __name__=="__main__":unittest.main()
