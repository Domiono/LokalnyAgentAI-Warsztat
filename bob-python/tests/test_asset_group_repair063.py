import unittest,tempfile
from pathlib import Path
from agent import Workspace,Memory
import gui,asset_group_repair063 as m
from asset_group_repair_fixture063 import FILES,EXPECTED,Q,RESULT
class NoModel:
 def complete(self,*a):raise AssertionError
class Repair(unittest.TestCase):
 def test_policy(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():p=d/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
   w=Workspace(d);new,original,edits,count=m.scan(w,"old/icon.png")
   self.assertEqual((new,count),("textures/icon.png",3))
   (d/"Other.gd").write_bytes(b'extends Node\nvar path = "res://old/icon.png"\n')
   with self.assertRaises(ValueError):m.scan(w,"old/icon.png")
 def test_chat(self):
  with tempfile.TemporaryDirectory() as td:
   d=Path(td)
   for k,v in FILES.items():p=d/k;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(v)
   dup=d/"duplicate/icon.png";dup.parent.mkdir();dup.write_bytes(FILES["textures/icon.png"])
   w=Workspace(d);memory=Memory(d/'m.sqlite');s=gui.State(w,memory,NoModel())
   try:
    self.assertIn("Nie przygotowałem grupy",s.action("chat_send",{"text":Q})["answer"])
    dup.unlink();self.assertIn(RESULT,s.action("chat_send",{"text":Q})["answer"])
    key=next(iter(w.groups));dup.write_bytes(FILES["textures/icon.png"])
    with self.assertRaises(ValueError):s.action("apply",{"id":key})
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),v)
    dup.unlink();self.assertIn("Zapisano zatwierdzoną grupę",s.action("apply",{"id":key})["answer"])
    for k,v in FILES.items():self.assertEqual((d/k).read_bytes(),EXPECTED.get(k,v))
   finally:memory.db.close()
