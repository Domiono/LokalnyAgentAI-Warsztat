import unittest,tempfile
from pathlib import Path
from unittest.mock import patch
import gui,source_switch058 as t,web_search
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
class SourceSwitch(unittest.TestCase):
 def test_policy(self):
  self.assertEqual(t.request('A na GitHubie?'),'github');self.assertEqual(t.request('Sprawdź też w Wikipedii'),'wiki');self.assertEqual(t.request('a w Crossref?'),'crossref');self.assertEqual(t.request('a w internecie?'),'web');self.assertIsNone(t.request('sprawdź w internecie'))
  for q in ['Czy masz dostęp do GitHuba?','Wyszukaj w GitHubie Godot','A w GitHubie i Wikipedii?']:self.assertIsNone(t.request(q))
  a={'kind':'search','scope':'wiki','query':'Godot','links':[{'url':'https://example.org/a'}]}
  self.assertEqual(t.query(a),'Godot')
  for b in [None,dict(a,scope='nbp'),dict(a,query='token=secret'),dict(a,links=[]),{'kind':'patch','query':'Godot'}]:self.assertIsNone(t.query(b))
  self.assertEqual(t.query({'kind':'research','research_query':'Godot','sources':['https://example.org/a']}),'Godot')
 def test_actual_routing(self):
  data={'query':'Godot','links':[{'url':'https://pl.wikipedia.org/wiki/Godot','label':'Godot','snippet':'Silnik'}],'provider':'Wikipedia'}
  result={'query':'Godot','links':[{'url':'https://github.com/godotengine/godot','label':'godotengine/godot','snippet':'source'}],'provider':'GitHub'}
  with tempfile.TemporaryDirectory() as d:
   m=Memory(':memory:');s=gui.State(Workspace(Path(d)),m,NoModel())
   with patch.object(web_search,'specialized',side_effect=[data,result]) as call:
    s.action('chat_send',{'text':'Wyszukaj w Wikipedii Godot'})
    answer=s.action('chat_send',{'text':'A na GitHubie?'})['answer'];self.assertIn('https://github.com/godotengine/godot',answer)
    self.assertEqual(call.call_args_list[1].args,('github','Godot'))
   with patch.object(t,'run',side_effect=ValueError) as call:
    self.assertIn('Zachowuję poprzednie',s.action('chat_send',{'text':'a w Wikipedii?'})['answer']);call.assert_called_once_with('wiki','Godot')
   m.db.close()
