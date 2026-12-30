"""Release-scope check, separate from the held experimental live Commons test."""
import tempfile,unittest
from pathlib import Path
from unittest.mock import patch
import gui, commons_images059 as c, tool_catalog058 as catalog
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError('No model expected')
class CommonsDeferred(unittest.TestCase):
 def test_explicit_route_no_network(self):
  with tempfile.TemporaryDirectory() as d:
   mem=Memory(':memory:'); s=gui.State(Workspace(Path(d)),mem,NoModel())
   with patch.object(c,'run',side_effect=AssertionError('Network must not run')) as run:
    for text in ('Wyszukaj tekstury w Wikimedia Commons wood texture','Wyszukaj w Wikimedia Commons password secret'):
     answer=s.action('chat_send',{'text':text})['answer']
     self.assertIn('wstrzymałem automatyczne metadane',answer)
     self.assertIn('Nie wysłałem zapytania',answer)
    run.assert_not_called()
   mem.db.close()
 def test_catalog_only_available_commands(self):
  self.assertFalse(any('Commons' in item['message'] for item in catalog.rows('search:commons')))
  self.assertTrue(any('Przygotuj render szkicu 3D z PBR'==item['message'] for item in catalog.rows('search:pbr')))
