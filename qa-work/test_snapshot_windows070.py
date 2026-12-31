"""Run only on genuine Windows, not a Linux mocked WinDLL."""
import hashlib,os,tempfile,unittest
from pathlib import Path
from snapshot_windows070 import permitted,Hold
class WinSnapshot(unittest.TestCase):
 def setUp(self):
  if os.name!='nt':raise RuntimeError('actual Windows required')
  self.t=tempfile.TemporaryDirectory();self.base=Path(self.t.name)
  self.root=self.base/'project';self.root.mkdir();self.folder=self.root/'assets';self.folder.mkdir()
  self.file=self.folder/'mesh.csv';self.data=b'a,b\n1,2\n';self.file.write_bytes(self.data)
  self.foreign=self.base/'foreign';self.foreign.mkdir();(self.foreign/'mesh.csv').write_bytes(b'synthetic foreign content')
 def tearDown(self):self.t.cleanup()
 def test_handle_exact(self):
  self.assertEqual(permitted(self.root,'assets/mesh.csv'),(self.data,hashlib.sha256(self.data).hexdigest()))
 def test_hardlink_rejected(self):
  self.file.unlink();os.link(self.foreign/'mesh.csv',self.file)
  with self.assertRaises(Hold):permitted(self.root,'assets/mesh.csv')
 def test_directory_rename_or_junction_race_cannot_read_foreign(self):
  import subprocess
  observed=[]
  def attempt(e):
   if e!='directory-opened':return
   try:self.folder.rename(self.root/'old')
   except OSError as err:
    observed.append(('blocked',getattr(err,'winerror',None)));return
   observed.append(('renamed',None))
   link=subprocess.run(['cmd','/d','/c','mklink','/J',str(self.folder),str(self.foreign)],capture_output=True,timeout=10)
   self.assertEqual(link.returncode,0,link.stderr)
  try:
   try:
    result=permitted(self.root,'assets/mesh.csv',checkpoint=attempt)
   except Hold:
    self.assertEqual(observed,[('renamed',None)])
   else:
    self.assertEqual(observed[0][0],'blocked');self.assertEqual(result[0],self.data)
  finally:
   if observed and observed[0][0]=='renamed' and self.folder.exists():os.rmdir(self.folder)
  self.assertTrue(observed)
 def test_file_cannot_mutate_while_held(self):
  observed=[]
  def attempt(e):
   if e=='file-opened':
    try:self.file.write_bytes(b'changed')
    except OSError as err:observed.append(getattr(err,'winerror',None))
  self.assertEqual(permitted(self.root,'assets/mesh.csv',checkpoint=attempt)[0],self.data)
  self.assertTrue(observed)
 def test_junction_outside_rejected(self):
  # Junctions do not require developer-mode symlink permission. Own fixture only.
  import subprocess
  link=self.root/'alias';r=subprocess.run(['cmd','/d','/c','mklink','/J',str(link),str(self.foreign)],capture_output=True,timeout=10)
  self.assertEqual(r.returncode,0,r.stderr)
  try:
   with self.assertRaises(Hold):permitted(self.root,'alias/mesh.csv')
  finally:os.rmdir(link)
 def test_limit_and_disallowed(self):
  for rel,limit in [('assets/mesh.csv',3),('../foreign/mesh.csv',100),('assets/mesh.csv:alternate',100)]:
   with self.assertRaises(Hold):permitted(self.root,rel,limit=limit)
if __name__=='__main__':unittest.main(verbosity=2)
