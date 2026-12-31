"""Fresh synthetic former-HOLD cases; user supplies expected outcomes, Bob never fits them."""
import json,re,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,example_repair059 as r,example_memory059 as m,function_probe059 as probe
CASES=json.loads((Path(__file__).resolve().parents[1]/'active_test_cases069.json').read_text())
class ActiveTest(unittest.TestCase):
 def test_locked_actual_state(self):
  for i,c in enumerate(CASES):
   with self.subTest(case=i),tempfile.TemporaryDirectory() as td:
    path=Path(td)/'f.py';path.write_bytes(c['source'].encode("utf-8"));db=Memory(':memory:');w=Workspace(td);state=gui.State(w,db,object())
    try:
     def send(q):return state.action('chat_send',{'text':q})['answer']
     seed='Zapisz testy w f.py dla '+' oraz '.join(f'{x} i {y} wynik {v:g}' for x,y,v in c['tests']);send(seed)
     ans=send('Dopasuj wzór w f.py do zapisanych testów');self.assertIn('Jaki powinien być wynik',ans);self.assertFalse(w.pending)
     f=probe.Function(c['target'],False)
     seen=set()
     for _ in range(9):
      if w.pending:break
      anchor=state.chat.last_anchor();self.assertEqual(anchor['scope'],r.SCOPE)
      raw=r.stored(state.chat);d={};r.plan(raw,state.chat.project_key(),'f.py',c['source'],d);args=d['_args'];self.assertNotIn(args,seen);seen.add(args)
      self.assertEqual(path.read_bytes(),c['source'].encode("utf-8"));self.assertIn('Zapisałem dodatkową próbę',send(f'Zapisz wynik {f.call(args):g} i dopasuj wzór'))
     self.assertEqual(len(w.pending),1);self.assertEqual(next(iter(w.pending.values()))['text'],c['target']);self.assertEqual(path.read_bytes(),c['source'].encode("utf-8"))
     self.assertTrue(len(seen)>=1)
    finally:db.db.close()
 def test_all_equivalent_no_invented_answer(self):
  self.assertIsNone(r.distinguish('f.py',['def f(x,y):\n return x + y\n','def f(x,y):\n return y + x\n'],[(1,2,3),(2,3,5),(0,0,0)]))
 def test_actual_two_round_branch(self):
  with tempfile.TemporaryDirectory() as td:
   src='def f(x,y):\n if x < y:\n  return x + y\n return x * y\n';p=Path(td)/'f.py';p.write_bytes(src.encode("utf-8"));db=Memory(':memory:');w=Workspace(td);state=gui.State(w,db,object())
   try:
    def send(q):return state.action('chat_send',{'text':q})['answer']
    send('Zapisz testy w f.py dla 1.5 i 3 wynik 4.5 oraz 2 i 2 wynik 4 oraz 4 i 1 wynik 5')
    self.assertIn('Jaki powinien być wynik dla 2 i 3?',send('Dopasuj wzór w f.py do zapisanych testów'))
    self.assertFalse(w.pending);first=state.chat.last_anchor()
    self.assertIn('Jaki powinien być wynik dla -2 i -2?',send('Zapisz wynik 6 i dopasuj wzór'))
    second=state.chat.last_anchor();self.assertEqual(second['scope'],r.SCOPE);self.assertNotEqual(first['tests'],second['tests']);self.assertFalse(w.pending);self.assertEqual(p.read_bytes(),src.encode("utf-8"))
    self.assertIn('po zmianie 5/5',send('Zapisz wynik 4 i dopasuj wzór'));self.assertEqual(next(iter(w.pending.values()))['text'],src.replace('x < y','x > y'));self.assertEqual(p.read_bytes(),src.encode("utf-8"))
   finally:db.db.close()
 def test_equivalent_bucket_and_stale(self):
  with tempfile.TemporaryDirectory() as td:
   c=CASES[0];p=Path(td)/'f.py';p.write_bytes(c['source'].encode("utf-8"));db=Memory(':memory:');w=Workspace(td);state=gui.State(w,db,object())
   try:
    def send(q):return state.action('chat_send',{'text':q})['answer']
    send('Zapisz testy w f.py dla '+' oraz '.join(f'{x} i {y} wynik {v:g}' for x,y,v in c['tests']))
    self.assertIn('dla 2 i 3?',send('Dopasuj wzór w f.py do zapisanych testów'));old=r.stored(state.chat)
    p.write_bytes((c['source']+'\n').encode("utf-8"));self.assertEqual(send('Zapisz wynik 9 i dopasuj wzór'),r.HOLD);self.assertEqual(r.stored(state.chat),old)
    p.write_bytes(c['source'].encode("utf-8"));send('Dopasuj wzór w f.py do zapisanych testów')
    self.assertIn(r.MANY,send('Zapisz wynik 11 i dopasuj wzór'));self.assertNotEqual(r.stored(state.chat),old);self.assertFalse(w.pending);self.assertEqual(p.read_bytes(),c['source'].encode("utf-8"))
   finally:db.db.close()
 def test_actual_crlf_two_round_exact_bytes(self):
  with tempfile.TemporaryDirectory() as td:
   src=b'def f(x,y):\r\n if x < y:\r\n  return x + y\r\n return x * y\r\n';p=Path(td)/'f.py';p.write_bytes(src);db=Memory(':memory:');w=Workspace(td);state=gui.State(w,db,object())
   try:
    def send(q):return state.action('chat_send',{'text':q})['answer']
    send('Zapisz testy w f.py dla 1.5 i 3 wynik 4.5 oraz 2 i 2 wynik 4 oraz 4 i 1 wynik 5')
    self.assertIn('Jaki powinien być wynik dla 2 i 3?',send('Dopasuj wzór w f.py do zapisanych testów'))
    self.assertIn('Jaki powinien być wynik dla -2 i -2?',send('Zapisz wynik 6 i dopasuj wzór'))
    self.assertEqual(p.read_bytes(),src);self.assertFalse(w.pending)
    self.assertIn('po zmianie 5/5',send('Zapisz wynik 4 i dopasuj wzór'))
    key,row=next(iter(w.pending.items()));expected=src.replace(b'x < y',b'x > y')
    self.assertEqual(row['text'].encode("utf-8"),expected);self.assertEqual(p.read_bytes(),src)
    state.action('apply',{'id':key});self.assertEqual(p.read_bytes(),expected)
   finally:db.db.close()
