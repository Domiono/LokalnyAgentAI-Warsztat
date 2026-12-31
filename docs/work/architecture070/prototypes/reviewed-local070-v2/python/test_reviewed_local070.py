import io,struct,zlib,wave,json,tempfile,pathlib,os,unittest
from unittest.mock import patch
import agent,gui,goal_flow068 as g
from reviewed_local070 import ReviewedLocal,Hold

def png(w,h):
 def ch(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress((b'\0'+b'\0'*(w*3))*h))+ch(b'IEND',b'')
def wav(n,rate):
 b=io.BytesIO()
 with wave.open(b,'wb') as w:w.setparams((n,2,rate,4,'NONE','not compressed'));w.writeframes(b'\0'*(2*n*4))
 return b.getvalue()
def obs(id,path,tool,metric):return dict(id=id,path=path,tool=tool,metric=metric)
def lit(id,op,*vals):return dict(lhs=id,relation=op,rhs={'literal':list(vals)})
def comp(id,op,rhs):return dict(lhs=id,relation=op,rhs={'observation':rhs})
class T(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.t.name)/'p';self.root.mkdir();self.original={'nagranie próbne.wav':wav(2,22050),'Tło.png':png(327,193),'Nowe.png':png(400,200),'Spis.csv':b'Kategoria;Koszt;Rok\nA;7;2026\nB;2;2026\nC;9;2026\nD;5;2026\n','Konfiguracja.json':b'{"a":1,"a":2,"b":3}'}
  for n,b in self.original.items():(self.root/n).write_bytes(b)
  self.s=gui.State(agent.Workspace(self.root),agent.Memory(pathlib.Path(self.t.name)/'chat.sqlite'),gui.PhotoOnlyModel(),network=False);self.r=ReviewedLocal(self.s,os.urandom(32));self.goal='Sprawdź dane projektu i powiedz czy spełniają moje wymagania.'
 def tearDown(self):self.s.m.db.close();self.t.cleanup()
 def proposal(self,rows):return {'goal_sha':g.sha(self.goal),'project':self.s.chat.project_key(),**rows}
 def review(self,rows,paths):return self.r.preview(self.goal,paths,rows,self.proposal(rows),explicit_host_review=True)
 def run_rows(self,rows,paths):
  with patch.object(self.r,'snapshot',side_effect=AssertionError('preview read')):p=self.review(rows,paths)
  self.assertFalse(p['source_read']);out=self.r.select(p['token'],self.goal,explicit_host_confirmation=True);self.assertEqual(out['status'],'verified');self.assertEqual({x.name:x.read_bytes() for x in self.root.iterdir()},self.original);return out
 def test_two_metrics_one_unicode_source(self):
  a=obs('a','nagranie próbne.wav','wav','Hz');b=obs('b',a['path'],'wav','kanały');o=self.run_rows(dict(outcome='compare',observations=[a,b],criteria=[lit('a','=',22050),lit('b','=',2)]),[a['path']]);self.assertEqual(o['read_count'],2);self.assertEqual(o['unique_sources'],1);self.assertTrue(o['all_met'])
 def test_json_duplicate_and_csv(self):
  a=obs('a','Konfiguracja.json','json','powtórzone klucze');b=obs('b','Spis.csv','csvstructure','rekordy');o=self.run_rows(dict(outcome='compare',observations=[a,b],criteria=[lit('a','=',0),lit('b','>=',4)]),[a['path'],b['path']]);self.assertEqual([x['met'] for x in o['criteria']],[False,True]);self.assertEqual(o['criteria'][0]['actual'],[1])
 def test_comparison_typed_rhs(self):
  a=obs('a','Tło.png','png','wymiary');b=obs('b','Nowe.png','png','wymiary');o=self.run_rows(dict(outcome='compare',observations=[a,b],criteria=[comp('b','>=','a')]),[a['path'],b['path']]);self.assertTrue(o['all_met']);self.assertEqual(o['criteria'][0]['actual'],[400,200]);self.assertEqual(o['criteria'][0]['target'],[327,193])
 def test_observe_only(self):
  a=obs('a','Spis.csv','csvstructure','kolumny');b=obs('b',a['path'],'csvstructure','rekordy');o=self.run_rows(dict(outcome='observe',observations=[a,b],criteria=[]),[a['path']]);self.assertEqual(o['values'],{'a':[3],'b':[4]});self.assertEqual(o['unique_sources'],1)
 def test_unmatched_and_private_and_stale_no_reads(self):
  a=obs('a','Spis.csv','csvstructure','kolumny');rows=dict(outcome='compare',observations=[a],criteria=[lit('a','=',3)]);p=self.proposal(rows)
  with patch.object(self.r,'snapshot',side_effect=AssertionError('unexpected read')):
   with self.assertRaises(Hold):self.r.preview(self.goal,[a['path']],rows,{**p,'outcome':'observe'},explicit_host_review=True)
   for wanted,mistaken in ((1,True),(3,3.0)):
    typed={**rows,'criteria':[lit('a','=',wanted)]};want=self.proposal(typed);wrong={**want,'criteria':[lit('a','=',mistaken)]};self.assertEqual(want,wrong)
    with self.assertRaises(Hold):self.r.preview(self.goal,[a['path']],typed,wrong,explicit_host_review=True)
   evil=obs('a','../Spis.csv','csvstructure','kolumny');bad={**rows,'observations':[evil]}
   with self.assertRaises(Hold):self.review(bad,[evil['path']])
   x=self.review(rows,[a['path']]);self.s.chat.add('user','Nowy cel')
   with self.assertRaises(Hold):self.r.select(x['token'],self.goal,explicit_host_confirmation=True)
 def test_clear_same_history_and_invisible_name_hold(self):
  a=obs('a','Spis.csv','csvstructure','kolumny');rows=dict(outcome='observe',observations=[a],criteria=[])
  self.s.chat.add('user','Ten sam tekst');before=self.r.current();x=self.review(rows,[a['path']]);self.s.chat.clear();self.s.chat.add('user','Ten sam tekst');self.assertNotEqual(before,self.r.current())
  with patch.object(self.r,'snapshot',side_effect=AssertionError('unexpected read')):
   with self.assertRaises(Hold):self.r.select(x['token'],self.goal,explicit_host_confirmation=True)
   evil=obs('a','Spis\u202e.csv','csvstructure','kolumny');bad={**rows,'observations':[evil]}
   with self.assertRaises(Hold):self.review(bad,[evil['path']])
 def test_changed_source_inconclusive_and_replay_held(self):
  a=obs('a','Spis.csv','csvstructure','rekordy');rows=dict(outcome='compare',observations=[a],criteria=[lit('a','>=',4)]);x=self.review(rows,[a['path']]);path=self.root/a['path'];v=self.r.select(x['token'],self.goal,explicit_host_confirmation=True,after_read=lambda _:path.write_bytes(b'Nowe\nA\n'));self.assertEqual(v['status'],'inconclusive');self.assertNotIn('criteria',v)
  with self.assertRaises(Hold):self.r.select(x['token'],self.goal,explicit_host_confirmation=True)
 def test_invalid_json_and_symlink_held(self):
  a=obs('a','Konfiguracja.json','json','powtórzone klucze');rows=dict(outcome='observe',observations=[a],criteria=[]);(self.root/a['path']).write_bytes(b'{');p=self.review(rows,[a['path']]);self.assertEqual(self.r.select(p['token'],self.goal,explicit_host_confirmation=True)['status'],'inconclusive')
  a=obs('a','Zewnetrzny.csv','csvstructure','rekordy');rows=dict(outcome='observe',observations=[a],criteria=[]);outside=pathlib.Path(self.t.name)/'outside.csv';outside.write_bytes(b'P\n1\n');(self.root/a['path']).symlink_to(outside);p=self.review(rows,[a['path']]);self.assertEqual(self.r.select(p['token'],self.goal,explicit_host_confirmation=True)['status'],'inconclusive')
if __name__=='__main__':unittest.main(verbosity=2)
