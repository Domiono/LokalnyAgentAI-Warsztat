import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,public_web
import research_pair062 as p
class NoModel:
 def complete(self,*a):raise AssertionError
class Pair(unittest.TestCase):
 def test_routes(self):
  self.assertEqual(p.request('Porównaj w internecie Silnik Alfa i Silnik Beta pod kątem licencji'),('Silnik Alfa','Silnik Beta','licencji'))
  self.assertEqual(p.request('Porównaj w internecie moje konto i Silnik Beta pod kątem licencji'),())
  self.assertEqual(p.request('Porównaj w internecie Silnik Alfa i Silnik Alfa pod kątem licencji'),())
  self.assertIsNone(p.request('Porównaj modele GLB a.glb i b.glb'))
 def test_chat(self):
  calls=[];reads=[]
  def search(q):
   calls.append(q);b=q.startswith('Silnik Beta');links=[{'url':'https://example.org/b' if b else 'https://example.org/a','label':'Test','snippet':'STALE'}]
   if b:links.append({'url':'https://example.net/d','label':'Decoy'})
   return {'provider':'Synthetic QA','links':links,'query':q}
  def read(url):
   reads.append(url);body={'a':'Silnik Alfa license MIT permits the example program for testing and modification.','b':'Silnik Beta license Apache permits distribution subject to the synthetic terms.','d':'Silnik Delta license is unrelated to the requested product and is a decoy.'}[url[-1]]
   return public_web.extract(('<title>QA</title><p>'+body+'</p>').encode(),url)
  with tempfile.TemporaryDirectory() as td,patch('web_search.search',side_effect=search),patch('public_web.read_url',side_effect=read):
   d=Path(td);m=Memory(d/'m.sqlite');s=gui.State(Workspace(d),m,NoModel())
   try:
    r=s.action('chat_send',{'text':'Porównaj w internecie Silnik Alfa i Silnik Beta pod kątem licencji'})['answer']
    self.assertIn('Silnik Alfa license MIT',r);self.assertIn('Silnik Beta license Apache',r);self.assertNotIn('Silnik Delta license',r);self.assertIn('Oba tematy mają odczytane fragmenty',r)
    self.assertEqual(calls,['Silnik Alfa license','Silnik Beta license'])
    self.assertEqual(reads,['https://example.org/a','https://example.org/b','https://example.net/d'])
    r=s.action('chat_send',{'text':'Porównaj w internecie moje konto i Silnik Beta pod kątem licencji'})['answer'];self.assertIn('Nie wysyłam prywatnego kontekstu',r);self.assertEqual(len(calls),2)
   finally:m.db.close()
 def test_partial(self):
  def run(q,*a,**k):
   if q.startswith('Silnik Beta'):return '',[],[]
   url='https://example.org/a';row={'kind':'web','url':url,'excerpts':['Silnik Alfa license MIT permits the example program for testing and modification.'],'citation_indexes':[0]};return '',[url],[row]
  with patch('research.run',side_effect=run):
   text,anchor=p.run(('Silnik Alfa','Silnik Beta','licencji'))
   self.assertIn('Porównanie niepełne',text);self.assertEqual(anchor['sources'],['https://example.org/a']);self.assertNotIn('research_query',anchor)
