import tempfile,unittest,zipfile,io,json,base64
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,local_bundle069 as b,goal_flow068 as g,project_model_save064 as m,model_context_metrics066 as mm
from local_bundle_fixture069 import *
class NoModel:
 def complete(self,*arg):raise AssertionError("no model authority")
class Bundle(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  for n,v in FILES.items():p=self.root/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):
  with patch("research.run",side_effect=AssertionError("network")):return self.state.action("chat_send",{"text":q})
 def actual(self,r,paths,files):
  self.assertIn("Przygotowałem lokalną kopię ZIP",r["answer"])
  i=r["history"][-1]["local_bundle069"]["id"];raw=self.state.chat.download_archive066(i);a=self.state.chat.last_anchor()
  check(raw,a,paths,files);return i,raw,a
 def test_context_and_explicit_current_bytes(self):
  self.send(PRE);old=g.ChatStore(self.state.chat).load();(self.root/"Config.json").write_bytes(MUTATION);files={**FILES,"Config.json":MUTATION}
  i,raw,a=self.actual(self.send(PACK),["Dane.csv","Config.json"],files)
  self.assertEqual(g.ChatStore(self.state.chat).load(),old)
  j,raw2,_=self.actual(self.send(EXPLICIT),["Obraz.png","folder/Notatka ze spacja.txt"],files);self.assertNotEqual(i,j)
  self.assertEqual(self.state.chat.download_archive066(i),raw);self.assertNotEqual(raw,raw2)
  self.assertEqual({p.relative_to(self.root).as_posix():p.read_bytes() for p in self.root.rglob('*') if p.is_file()},files)
 def test_mixed_partial_missing_and_private(self):
  self.send(PRE)
  with patch.object(b,"pack",side_effect=AssertionError("no archive")):
   for q in (MIXED,"Spakuj te pliki i wyślij","Spakuj Dane.csv i brak.json do ZIP","Spakuj Dane.csv i hasla.json do ZIP","Spakuj Dane.csv i ../Config.json do ZIP","Spakuj Dane.csv i Config.json do ZIP i usuń"):
    r=self.send(q);self.assertNotIn("local_bundle069",r["history"][-1],q)
  (self.root/"Obraz.png").write_bytes(b"bad")
  self.send("Sprawdź Dane.csv i Obraz.png")
  with patch.object(b,"pack",side_effect=AssertionError("partial must not pack")):self.assertEqual(self.send(PACK)["answer"],b.HOLD)
 def test_secrets_and_model_type_isolation(self):
  (self.root/"Dane.csv").write_bytes(b'password=secret')
  self.assertEqual(self.send("Spakuj Dane.csv do ZIP")["answer"],b.BAD)
  self.actual(self.send("Spakuj model.glb do ZIP"),["model.glb"],FILES)
  self.assertIsNone(m.latest(self.state.chat));self.assertIsNone(mm.previous(self.state.chat,self.state.chat.last_anchor()))
  self.assertIn("Nie zapisałem modelu",self.send("Zapisz ten model 3D w projekcie jako kopiowany.glb")["answer"])
  self.assertFalse((self.root/"kopiowany.glb").exists())
 def test_download_tamper_reset(self):
  self.send(PRE);i,raw,a=self.actual(self.send(PACK),["Dane.csv","Config.json"],FILES)
  bad=bytearray(raw);bad[30]^=1
  with self.state.chat.db:self.state.chat.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(bytes(bad),i))
  with self.assertRaises(ValueError):self.state.chat.download_archive066(i)
  with self.state.chat.db:self.state.chat.db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(raw,i))
  self.send("Zmień temat")
  with self.assertRaises(ValueError):self.state.chat.download_archive066(i)
 def test_exact_pbr_pack_and_zip_ownership(self):
  from pack_fixture057 import FILES as MAPS
  from png_alpha056 import decode
  import pbr_pack057
  for n,v in MAPS.items():(self.root/n).write_bytes(v)
  q="Spakuj mapy PBR AO ao.png roughness rough.png metallic metal.png"
  self.assertIsNone(b.request(q))
  r=self.send(q);self.assertIn("R = AO, G = roughness, B = metallic",r["answer"])
  rgb=decode(base64.b64decode(r["photo_image"]));self.assertEqual(rgb[:3],(8,8,3))
  self.assertEqual(rgb[3],bytes(c for y in range(8) for x in range(8) for c in (20+x,90+y,(x*17+y*3)%256)))
  with patch.object(pbr_pack057,"run",side_effect=AssertionError("partial PBR pack")),patch.object(b,"pack",side_effect=AssertionError("partial ZIP pack")):
   for suffix in (" i wyślij"," i usuń ao.png"," do ZIP"):
    self.assertEqual(self.send(q+suffix)["answer"],b.HOLD)
  self.actual(self.send("Spakuj ao.png i rough.png i metal.png do ZIP"),["ao.png","rough.png","metal.png"],MAPS)
  self.assertEqual({n:(self.root/n).read_bytes() for n in MAPS},MAPS)
 def test_paths_parser_full_scope(self):
  self.assertEqual(b.request(EXPLICIT),("paths",("Obraz.png","folder/Notatka ze spacja.txt")))
  self.assertEqual(b.request("Spakuj te pliki"),("context",()))
  for q in ("Spakuj te pliki i wyślij","Spakuj ../Dane.csv do ZIP","Spakuj Dane.csv i dane.csv do ZIP","Spakuj pliki .env i Dane.csv do ZIP","Spakuj Dane.csv, do ZIP"):
   self.assertEqual(b.request(q),("hold",()),q)
if __name__=="__main__":unittest.main()
