import base64,hashlib,json,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
import gui,github_file058 as f
class NoModel:
 def complete(self,*a):raise AssertionError
class File(unittest.TestCase):
 def test_blob(self):
  data=b'alpha\npassword="SYNTHETIC_QA"\nlast\n';r={'type':'file','path':'core/test.py','encoding':'base64','content':base64.b64encode(data).decode(),'size':len(data),'sha':hashlib.sha1(f'blob {len(data)}\0'.encode()+data).hexdigest(),'html_url':'https://github.com/o/r/blob/main/core/test.py'}
  result=f.parse(json.dumps(r).encode(),'o/r','core/test.py',1,3);self.assertIn('1: alpha',result);self.assertIn('2: [ukryto',result);self.assertIn('3: last',result);self.assertNotIn('SYNTHETIC_QA',result)
  with self.assertRaises(ValueError):f.parse(json.dumps({**r,'sha':'0'*40}).encode(),'o/r','core/test.py',1,3)
  with self.assertRaises(ValueError):f.check('o/r','../x.py',1,2)
  with self.assertRaises(ValueError):f.check('o/r','core/test.py',1,21)
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   m=Memory(Path(d)/'m.sqlite');s=gui.State(Workspace(Path(d)),m,NoModel())
   with patch.object(f,'run_detail',return_value=('PUBLIC CODE',{'kind':'project_read'})) as call:self.assertIn('PUBLIC CODE',s.action('chat_send',{'text':'Pokaż kod z repozytorium o/r plik core/test.py wiersze 1-3'})['answer']);call.assert_called_once_with('o/r','core/test.py',1,3)
   m.db.close()
