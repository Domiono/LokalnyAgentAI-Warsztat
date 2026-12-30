import unittest
import research_select059 as s
class TestSelectedResults(unittest.TestCase):
 def test_select(self):
  self.assertEqual(s.request('Przeczytaj wyniki 1 i 3'),[1,3])
  self.assertEqual(s.request('Sprawdź wynik 2'),[2])
  self.assertEqual(s.request('Przeczytaj wyniki 1, 2 i 3 i podsumuj'),[1,2,3])
  for bad in ['Przeczytaj wyniki 1 i 1','Przeczytaj wynik 6','Przeczytaj wyniki 1,2,3,4']:self.assertEqual(s.request(bad),[])
  self.assertIsNone(s.request('Przeczytaj wyniki'))
 def test_scope_and_selection(self):
  rows=[{'url':f'https://example.org/{i}'} for i in range(1,4)]
  a={'kind':'search','scope':'wiki','query':'Godot','links':rows}
  self.assertEqual(s.saved(a,[1,3])[1]['links'],[rows[0],rows[2]])
  self.assertIsNone(s.saved(a,[4]))
  self.assertIsNone(s.saved({**a,'scope':'feed'},[1]))
  self.assertIsNone(s.saved({**a,'links':[{'url':'https://127.0.0.1/'}]},[1]))
  self.assertIsNone(s.saved({**a,'links':[rows[0],rows[0]]},[1,2]))
