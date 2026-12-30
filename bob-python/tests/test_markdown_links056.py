import tempfile,unittest
from pathlib import Path
import gui
import markdown_links056 as md
from agent import Workspace,Memory
CASE='[doc](good.txt)\n![image](missing.png)\n[external](https://example.com/secret-info)\n[anchor](#a)\n[bad](../out.txt)\n```md\n[x](ignored.md)\n```\n<!-- [comment](ignored.txt) -->\n`[inline](ignored.txt)`\n'
class NoModel:
 def complete(self,*a):raise AssertionError
class MarkdownLinks(unittest.TestCase):
 def test_bounded_and_privacy(self):
  checked=[]
  def exists(p):checked.append(p);return p.endswith('good.txt')
  r=md.report(CASE,'docs/readme.md',exists)
  self.assertEqual(checked,['docs/good.txt','docs/missing.png'])
  self.assertIn('lokalne dostępne 1, brak pliku 1, zewnętrzne 1, kotwice 1, niepotwierdzone 1',r)
  self.assertIn('wierszach: 2.',r)
  for forbidden in ('secret-info','ignored','missing.png','good.txt'):self.assertNotIn(forbidden,r)
  self.assertIn('Kontrola skrócona',md.report('[x](a.txt)\n'*61,'a.md',lambda p:False))
 def test_actual_route(self):
  self.assertEqual(md.request('Sprawdź odnośniki w pliku docs/readme.md'),'docs/readme.md')
  self.assertIsNone(md.request('Usuń linki w pliku docs/readme.md'))
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'docs').mkdir();p=root/'docs/readme.md';p.write_text(CASE,encoding='utf-8');(root/'docs/good.txt').write_text('ok')
   m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Sprawdz linki w pliku docs/readme.md'})['answer']
   self.assertIn('Brak pliku w wierszach: 2.',r);self.assertEqual(p.read_text(),CASE);m.db.close()
