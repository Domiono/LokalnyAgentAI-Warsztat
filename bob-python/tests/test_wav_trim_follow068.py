"""Actual local natural dialogue + retained PCM bytes and receipt recovery."""
import json,os,struct,sys,subprocess,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui,wav_trim_follow068 as wav,artifact_receipt068 as receipt,goal_flow068 as flow
from agent import Workspace,Memory
from measurement_follow_fixture067 import FILES
def pcm(samples,channels=1,rate=8000):
 data=struct.pack("<"+"h"*len(samples),*samples)
 return b"RIFF"+struct.pack("<I",36+len(data))+b"WAVEfmt "+struct.pack("<IHHIIHH",16,1,channels,rate,rate*channels*2,channels*2,16)+b"data"+struct.pack("<I",len(data))+data
AUDIO=pcm([0,0,1200,0,-8,32767,0,0,0]);EXPECTED=pcm([1200,0,-8,32767])
COPY="Zrób osobną kopię nagrania bez ciszy na początku i końcu"
class NoModel:
 def complete(self,*arg):raise AssertionError("no model authority")
class TestWavFollow(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=Path(self.t.name)
  (self.root/"Nagranie.wav").write_bytes(AUDIO);(self.root/"Dane.csv").write_bytes(FILES["Dane.csv"])
  self.mem=Memory(":memory:");self.state=gui.State(Workspace(self.root),self.mem,NoModel())
 def tearDown(self):self.mem.db.close();self.t.cleanup()
 def send(self,q):
  with patch("research.run",side_effect=AssertionError("no network")):return self.state.action("chat_send",{"text":q})["answer"]
 def goal(self):self.assertIn("2/2 ma odczyt",self.send("Sprawdź Nagranie.wav i Dane.csv"))
 def test_copy_from_exact_verified_scope_without_filename(self):
  self.goal();(self.root/"nagranie-bez-ciszy.wav").write_bytes(b"occupied")
  r=self.send(COPY);self.assertIn("Zapisano nową kopię WAV nagranie-bez-ciszy-2.wav",r);self.assertIn("2 zerowych ramek z początku i 3 z końca",r)
  self.assertEqual((self.root/"Nagranie.wav").read_bytes(),AUDIO);self.assertEqual((self.root/"nagranie-bez-ciszy-2.wav").read_bytes(),EXPECTED);self.assertEqual((self.root/"nagranie-bez-ciszy.wav").read_bytes(),b"occupied")
  store=receipt.ChatStore(self.state.chat,receipt.WAV_KEY);row=receipt.load(store);self.assertEqual(row["phase"],"verified");self.assertEqual(row["spec"]["frames"],4);self.assertIsNone(receipt.load(receipt.ChatStore(self.state.chat)))
  with patch.object(wav,"publish",side_effect=AssertionError("no replay")):
   self.assertIn("nie ponawiałem zapisu",self.send("Sprawdź zapis kopii WAV"));self.assertEqual(row,receipt.load(store))
 def test_offer_and_copy_confirmation_no_premature_read(self):
  self.goal()
  with patch.object(wav,"read",side_effect=AssertionError("premature read")):
   self.assertIn("Tak, zrób kopię",self.send("Usuń ciszę z początku i końca"))
  self.assertFalse((self.root/"nagranie-bez-ciszy.wav").exists())
  self.assertIn("Zapisano nową kopię WAV",self.send("Tak, zrób kopię"))
 def test_two_audio_real_choices_and_explicit_new_name(self):
  v=pcm([0,0,1,-2,0,0],2);(self.root/"Stereo.wav").write_bytes(v)
  self.assertIn("2/2 ma odczyt",self.send("Sprawdź Nagranie.wav i Stereo.wav"))
  with patch.object(wav,"read",side_effect=AssertionError("ambiguous read")):
   r=self.send("Wytnij ciszę z obu brzegów jako Wynik.wav");self.assertIn("1. Nagranie.wav",r);self.assertIn("2. Stereo.wav",r)
  self.assertIn("Zapisano nową kopię WAV Wynik.wav",self.send("2"));self.assertEqual((self.root/"Wynik.wav").read_bytes(),pcm([1,-2],2))
 def test_mixed_one_edge_and_collision_before_read(self):
  self.goal();(self.root/"Wynik.wav").write_bytes(b"occupied")
  with patch.object(wav,"read",side_effect=AssertionError("unauthorized read")):
   for q in (COPY+" i wyślij na GitHub",COPY+", usuń oryginał",COPY+"; nadpisz wcześniejszą kopię","Usuń ciszę z początku w nowej kopii"):
    self.assertIn("Nie potwierdziłem jednego lokalnego celu",self.send(q),q)
   self.assertIn("Nazwa kopii jest zajęta",self.send("Wytnij ciszę z obu brzegów jako Wynik.wav"))
  self.assertEqual((self.root/"Wynik.wav").read_bytes(),b"occupied");self.assertEqual((self.root/"Nagranie.wav").read_bytes(),AUDIO)
 def test_stale_report_no_copy_and_all_silence_no_copy(self):
  self.goal();(self.root/"Nagranie.wav").write_bytes(pcm([0,0,5,0]))
  self.assertIn("Aktualny pomiar WAV różni się",self.send(COPY));self.assertFalse((self.root/"nagranie-bez-ciszy.wav").exists())
  (self.root/"Nagranie.wav").write_bytes(pcm([0]*8));self.goal()
  self.assertIn("Nie przygotowałem kopii",self.send(COPY));self.assertFalse((self.root/"nagranie-bez-ciszy.wav").exists())
 def test_mixed_confirmation_and_selection_do_not_read(self):
  self.goal()
  with patch.object(wav,"read",side_effect=AssertionError("premature read")):
   self.assertIn("Tak, zrób kopię",self.send("Usuń ciszę z początku i końca"))
   self.assertIn("Nie potwierdziłem jednego",self.send("Tak, zrób kopię i wyślij"))
  self.assertFalse((self.root/"nagranie-bez-ciszy.wav").exists())
  (self.root/"Stereo.wav").write_bytes(pcm([0,0,1,-2,0,0],2))
  self.assertIn("2/2 ma odczyt",self.send("Sprawdź Nagranie.wav i Stereo.wav"))
  with patch.object(wav,"read",side_effect=AssertionError("premature ambiguous read")):
   self.assertIn("Które wcześniejsze",self.send("Usuń ciszę z początku i końca w nowej kopii"))
   self.assertIn("Nie potwierdziłem jednego",self.send("2 i wyślij"))
  self.assertIn("Zapisano nową kopię WAV stereo-bez-ciszy.wav",self.send("2"))
 def test_typed_receipt_old_png_and_wrong_kind(self):
  h="a"*64;png=receipt.spec(h,h,h,"a.png",h,"b.png",h,35,16,16)
  w=receipt.wav_spec(h,h,h,"a.wav",h,"b.wav",h,52,9,4,8000,1,2,3)
  self.assertEqual(set(png),receipt.FIELDS|{"spec_sha"});self.assertEqual(w["format"],"wav")
  with self.assertRaises(ValueError):receipt.prepare(receipt.ChatStore(self.state.chat),w)
  with self.assertRaises(ValueError):receipt.prepare(receipt.ChatStore(self.state.chat,receipt.WAV_KEY),png)
  for change in ({"frames":5},{"channels":2},{"lead":0,"tail":0},{"rate":10},{"size":54},{"source":"a.png"}):
   bad={**w,**change};bad["spec_sha"]=receipt.digest({k:v for k,v in bad.items() if k!="spec_sha"})
   with self.assertRaises(ValueError):receipt.validate_spec(bad)
 def test_partial_plan_no_read(self):
  (self.root/"Bad.png").write_bytes(b"bad")
  self.assertIn("1/2 ma odczyt",self.send("Sprawdź Nagranie.wav i Bad.png"))
  with patch.object(wav,"read",side_effect=AssertionError("partial read")):self.assertIn("niepotwierdzone kroki",self.send(COPY))
 def test_recover_after_real_process_exit_post_publish(self):
  db=self.root/"journal.sqlite";script="""import os,sys,gui,wav_trim_follow068 as w
from agent import Workspace,Memory
from pathlib import Path
class N:
 def complete(self,*arg):raise AssertionError('no model')
s=gui.State(Workspace(Path(sys.argv[1])),Memory(sys.argv[2]),N())
s.action('chat_send',{'text':'Sprawdz Nagranie.wav i Dane.csv'})
p=w.publish
def die(dst,data):
 p(dst,data);os._exit(79)
w.publish=die
s.action('chat_send',{'text':'Zrob osobna kopie nagrania bez ciszy na poczatku i koncu'})
"""
  result=subprocess.run([sys.executable,"-c",script,str(self.root),str(db)],cwd=Path(__file__).resolve().parents[1],timeout=30)
  self.assertEqual(result.returncode,79);target=self.root/"nagranie-bez-ciszy.wav";self.assertEqual(target.read_bytes(),EXPECTED)
  self.mem.db.close();self.mem=Memory(str(db));self.state=gui.State(Workspace(self.root),self.mem,NoModel())
  store=receipt.ChatStore(self.state.chat,receipt.WAV_KEY);self.assertEqual(receipt.load(store)["phase"],"writing")
  with patch.object(wav,"publish",side_effect=AssertionError("no replay")):self.assertIn("Sprawdziłem istniejącą kopię WAV",self.send("Sprawdź zapis kopii WAV"))
  self.assertEqual(receipt.load(store)["phase"],"verified");self.assertTrue(receipt.load(store)["recovered"]);self.assertEqual(target.read_bytes(),EXPECTED)
if __name__=="__main__":unittest.main()
