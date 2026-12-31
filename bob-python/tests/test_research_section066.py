import unittest,tempfile
from unittest.mock import patch
from research_section_fixture066 import *
import research,web_search,research_source052,section_evidence066 as se
class Sections066(unittest.TestCase):
 def test_no_detached_context(self):
  for i in (0,1,3):self.assertFalse(read(URLS[i]).get('section_contexts066'))
  self.assertEqual(read(URLS[2])['section_contexts066'],[{'heading':'Silnik Gamma','body':BODY[2]}])
  for html in ('<main><h2>Silnik Gamma</h2><div>Other subject</div><p>'+BODY[2]+'</p></main>','<nav><h2>Silnik Gamma</h2><p>'+BODY[2]+'</p></nav><main><p>'+BODY[0]+'</p></main>','<main><h2>Silnik Gamma</h2><p hidden>'+BODY[2]+'</p></main>'):
   p=public_web.extract(html.encode(),URLS[2]);self.assertFalse(p.get('section_contexts066'),html)
 def test_prioritize_actual_context(self):
  events=[];reads=[]
  def r(u):reads.append(u);return read(u)
  text,links,rows=research.run(Q,QUERY,search=search,reader=r,prefer_full=True,preview=events.append)
  self.assertEqual(reads,URLS);self.assertEqual(links,SELECTED);self.assertIn(EXPECTED,text);self.assertIn('częściowych odczytów',text);self.assertNotIn('UNVERIFIED',text)
  self.assertFalse(rows[0].get('section_context066'));self.assertEqual(rows[1]['section_context066'],{'heading':'Silnik Gamma','body_index':0});self.assertTrue(all('Nagłówek sekcji' in e['text'] and '[S' not in e['text'] for e in events if e['url'] in (URLS[2],URLS[4])))
  self.assertIn('Nagłówek sekcji (kontekst cytatu, nie potwierdzenie)',text)
  self.assertEqual(rows[1]['excerpts'][0],BODY[2]);self.assertNotIn('„Silnik Gamma '+BODY[2]+'”',text)
  a={'kind':'research','sources':links,'read_sources':rows};follow=research_source052.result(a,2,'');self.assertIn('Nagłówek sekcji',follow);self.assertIn(BODY[2],follow);self.assertIn('Nie pobierałem strony ponownie',follow)
  import research_bundle054
  bundled=research_bundle054.saved_rows(rows,QUERY);self.assertEqual(bundled[1]['section_context066'],rows[1]['section_context066'])
 def test_bad_metadata(self):
  self.assertEqual(se.saved_label({'section_context066':{'heading':'test','body_index':1},'citation_indexes':[0],'excerpts':['body']}),'')
 def test_actual_dispatch(self):
  import gui
  from agent import Workspace,Memory
  class NoModel:
   def complete(self,*args):raise AssertionError('Unexpected inference')
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(':memory:');state=gui.State(Workspace(d),mem,NoModel())
   with patch.object(web_search,'search',side_effect=search) as s,patch.object(public_web,'read_url',side_effect=read) as r:
    result=state.action('chat_send',{'text':Q});self.assertIn(EXPECTED,result['answer']);self.assertEqual(result['history'][-1]['sources'],SELECTED)
    result=state.action('chat_send',{'text':FOLLOW});self.assertIn('Nagłówek sekcji',result['answer']);self.assertIn(BODY[2],result['answer']);self.assertEqual(s.call_count,1);self.assertEqual(r.call_count,5)
   mem.db.close()
