"""Actual PBR source and rendered sphere, exact SHA reuse, mutation and reset."""
import tempfile,time,hashlib,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel
import pbr_sphere059 as sphere
from pbr_verify054 import INVALID,EMPTY
class SphereCache(unittest.TestCase):
 def test_actual_repeated_verified_sphere(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);s=State(Workspace(root),Memory(":memory:"),PhotoOnlyModel());s.materials.root=root/"mat";chat=s.chat;db=chat.db
   try:
    chat.send("Zrob teksture PBR drewna 1024")
    source=db.execute("SELECT message_id,png,archive FROM chat_media WHERE archive IS NOT NULL").fetchone()
    self.assertIsNotNone(source)
    t=time.monotonic();first=sphere.preview(chat,"lewej");cold=time.monotonic()-t
    self.assertIn("Światło z lewej",first["answer"])
    sphere_mid=db.execute("SELECT MAX(message_id) FROM chat_media").fetchone()[0]
    png=db.execute("SELECT png FROM chat_media WHERE message_id=?",(sphere_mid,)).fetchone()[0]
    with patch.object(sphere,"render",side_effect=AssertionError("re-render of exact same artifact")),patch.object(sphere,"_archive",side_effect=AssertionError("decompress exact previously verified archive")):
     t=time.monotonic();second=sphere.preview(chat,"lewej");warm=time.monotonic()-t
    self.assertIn("Odtworzyłem podgląd",second["answer"])
    alias=db.execute("SELECT MAX(message_id) FROM chat_media_refs WHERE source_id=?",(sphere_mid,)).fetchone()[0]
    import base64
    self.assertEqual(base64.b64decode(chat.preview_media066(alias)["data"]),png)
    self.assertEqual(db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0],2)
    right=sphere.preview(chat,"prawej");self.assertIn("Światło z prawej",right["answer"])
    self.assertEqual(db.execute("SELECT COUNT(*) FROM chat_media").fetchone()[0],3)
    # Exact cached source SHA changed at same length. Old verified output cannot be used.
    broken=b"BAD!"+source[2][4:]
    self.assertEqual(len(broken),len(source[2]));db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(broken,source[0]));db.commit()
    with patch.object(sphere,"render",side_effect=AssertionError("corrupt source rendered")):
     self.assertEqual(sphere.preview(chat,"lewej")["answer"],INVALID)
    db.execute("UPDATE chat_media SET archive=? WHERE message_id=?",(source[2],source[0]));db.commit()
    restored=sphere.preview(chat,"lewej");self.assertNotIn("Odtworzyłem podgląd",restored["answer"])
    current=db.execute("SELECT MAX(message_id) FROM chat_media").fetchone()[0]
    self.assertEqual(db.execute("SELECT png FROM chat_media WHERE message_id=?",(current,)).fetchone()[0],png)
    # Cached PNG mutation: miss and actual fresh verified render; don't overwrite old result.
    corrupt=png[:-1]+bytes([png[-1]^1]);db.execute("UPDATE chat_media SET png=? WHERE message_id=?",(corrupt,current));db.commit()
    again=sphere.preview(chat,"lewej");self.assertNotIn("Odtworzyłem podgląd",again["answer"])
    self.assertEqual(db.execute("SELECT png FROM chat_media WHERE message_id=?",(current,)).fetchone()[0],corrupt)
    self.assertEqual(db.execute("SELECT png FROM chat_media ORDER BY message_id DESC LIMIT 1").fetchone()[0],png)
    db.execute("UPDATE chat_messages SET context_reset=1 WHERE id=(SELECT MAX(id) FROM chat_messages)");db.commit()
    self.assertEqual(sphere.preview(chat,"lewej")["answer"],EMPTY)
    self.assertEqual(db.execute("SELECT png,archive FROM chat_media WHERE message_id=?",(source[0],)).fetchone(),source[1:])
    print(f"Actual 1024 sphere cold {cold:.3f}s, exact SHA reuse {warm:.3f}s, PNG {len(png)} B, SHA256 {hashlib.sha256(png).hexdigest()}, no duplicate blob; corruption/reset held.")
   finally:s.m.db.close()
if __name__=="__main__":unittest.main()
