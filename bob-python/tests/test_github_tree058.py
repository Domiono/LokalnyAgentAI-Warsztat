import json,unittest,tempfile
from unittest.mock import patch
from pathlib import Path
from agent import Workspace,Memory
import gui,github_tree058 as t
class NoModel:
 def complete(self,*a):raise AssertionError('no model')
class Tree(unittest.TestCase):
 def test_tree(self):
  rows=[dict(name='z.py',type='file',path='core/z.py',size=12),dict(name='math',type='dir',path='core/math',size=0),dict(name='wrong',type='dir',path='wrong',size=0),dict(name='.env',type='file',path='core/.env',size=4),dict(name='sub',type='file',path='core/sub',size=0,submodule_git_url='https://example.org'),dict(name='link',type='symlink',path='core/link',size=0)]
  a=t.parse(json.dumps(rows).encode(),'godotengine/godot','core');self.assertIn('Folder: math/',a);self.assertIn('Plik: z.py (12 B)',a);self.assertNotIn('.env',a);self.assertNotIn('wrong',a);self.assertNotIn('submodule',a);self.assertIn('2 z 6',a);self.assertLess(a.index('Folder'),a.index('Plik:'))
  for p in ['..','core/../x','secret','core/.env','core//math']:self.assertFalse(t.safe(p))
  self.assertEqual(t.request('Pokaż pliki repozytorium godotengine/godot w folderze core'),('godotengine/godot','core'));self.assertIsNone(t.request('Pokaż pliki mojego projektu'))
  with self.assertRaises(ValueError):t.parse(b'{"type":"file"}','o/r','')
 def test_no_model(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(Path(d)/'m.sqlite');s=gui.State(Workspace(Path(d)),m,NoModel())
   with patch.object(t,'run',return_value='PUBLIC CONTENT') as call:self.assertIn('PUBLIC CONTENT',s.action('chat_send',{'text':'Pokaż pliki repozytorium godotengine/godot w folderze core'})['answer']);call.assert_called_once_with('godotengine/godot','core')
   m.db.close()
