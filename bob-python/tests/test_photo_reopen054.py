import unittest,tempfile,struct,zlib,base64
from pathlib import Path
from agent import Workspace,Memory
from gui import State
from photo_reopen054 import requested
def png_fixture():
 def chunk(t,d):return struct.pack(">I",len(d))+t+d+struct.pack(">I",zlib.crc32(t+d)&0xffffffff)
 return b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR",struct.pack(">2I5B",512,512,8,2,0,0,0))+chunk(b"IDAT",zlib.compress((b"\0"+b"\x90\x20\x80"*512)*512))+chunk(b"IEND",b"")
class NoModel:
 def complete(self,*a):raise AssertionError("Unexpected inference")
class TestReopen(unittest.TestCase):
 def test_original_ref(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(":memory:");s=State(Workspace(d),mem,NoModel())
   png=png_fixture();url="https://github.com/example/work/actions/runs/99"
   s.chat.add("assistant","Gotowe zdjęcie",png,url)
   for i in range(3):s.chat.add("assistant","other "+str(i))
   r=s.chat.send("Pokaż ostatni wygenerowany obraz");mid=r["history"][-1]["media_id"]
   self.assertEqual(base64.b64decode(s.chat.media(mid)["data"]),png)
   self.assertEqual(s.chat.db.execute("SELECT COUNT(*) FROM chat_media WHERE png IS NOT NULL").fetchone()[0],1)
   for _ in range(30):s.chat.send("Pokaż ostatni obraz")
   mid=s.chat.history()[-1]["media_id"];self.assertEqual(base64.b64decode(s.chat.media(mid)["data"]),png)
   self.assertEqual(s.chat.db.execute("SELECT COUNT(*) FROM chat_media WHERE png IS NOT NULL").fetchone()[0],1)
   s.chat.clear();self.assertEqual(s.chat.db.execute("SELECT COUNT(*) FROM chat_media_refs").fetchone()[0],0)
   self.assertIn("Nie ma zachowanego",s.chat.send("Pokaż ostatni obraz")["answer"])
 def test_exclude(self):
  with tempfile.TemporaryDirectory() as d:
   s=State(Workspace(d),Memory(":memory:"),NoModel());png=png_fixture()
   s.chat.add("assistant","model",png,"https://github.com/example/work/actions/runs/99",b"model")
   self.assertIn("Nie ma zachowanego",s.chat.send("Pokaż ostatni obraz")["answer"])
   self.assertTrue(requested("Wyświetl ostatnie zdjęcie"));self.assertFalse(requested("Wygeneruj ostatni obraz"))
