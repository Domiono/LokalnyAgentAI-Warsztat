import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,public_web
import research_pair_follow062 as p
class NoModel:
 def complete(self,*a):raise AssertionError
class Follow(unittest.TestCase):
 def test_chat(self):
  calls=[];reads=[]
  pages={"Silnik Alfa license":"/a","Silnik Beta license":"/b","Silnik Alfa price":"/c","Silnik Beta price":None,"Silnik Alfa system requirements":"/e","Silnik Beta system requirements":"/f"}
  bodies={'a':'Silnik Alfa license MIT permits the example program for testing and modification.','b':'Silnik Beta license Apache permits distribution subject to the synthetic terms.','c':'Silnik Alfa price is 150 units in this synthetic example.','e':'Silnik Alfa system requirements include 4 GB RAM in the synthetic example.','f':'Silnik Beta system requirements include 6 GB RAM in the synthetic example.'}
  def search(q):
   calls.append(q);return {'provider':'Synthetic QA','query':q,'links':[{'label':'QA','url':'https://example.org'+pages[q]}] if pages[q] else []}
  def read(u):reads.append(u);return public_web.extract(('<title>QA</title><p>'+bodies[u[-1]]+'</p>').encode(),u)
  with tempfile.TemporaryDirectory() as td,patch('web_search.search',side_effect=search),patch('public_web.read_url',side_effect=read):
   d=Path(td);m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    r=s.action('chat_send',{'text':'Porównaj w internecie Silnik Alfa i Silnik Beta pod kątem licencji'})['answer'];self.assertIn('Silnik Beta license Apache',r)
    r=s.action('chat_send',{'text':'A ile to kosztuje?'})['answer'];self.assertIn('Porównanie niepełne',r);self.assertIn('Silnik Alfa price is 150',r)
    r=s.action('chat_send',{'text':'A pod kątem wymagań sprzętowych?'})['answer'];self.assertIn('Silnik Alfa system requirements include 4 GB',r);self.assertIn('Silnik Beta system requirements include 6 GB',r)
    r=s.action('chat_send',{'text':'A co z moim kontem?'})['answer'];self.assertIn('Nie zgaduję',r)
    self.assertEqual(calls,list(pages));self.assertEqual(reads,['https://example.org/'+x for x in ('a','b','c','e','f')])
   finally:m.db.close()
 def test_plan(self):
  anchor={'kind':'research','research_pair062':True,'research_pair_topics062':['Silnik Alfa','Silnik Beta']}
  self.assertEqual(p.plan(anchor,p.request('A co z ceną?',anchor)),('Silnik Alfa','Silnik Beta','ceny'))
  self.assertIsNone(p.plan(anchor,'moje konto'))
  self.assertIsNone(p.request('A ile to kosztuje?',{'kind':'research'}))
  self.assertIsNone(p.plan({'kind':'research','research_pair062':True},'ceny'))
