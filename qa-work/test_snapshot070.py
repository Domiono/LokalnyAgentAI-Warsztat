import os,tempfile,unittest,hashlib
from pathlib import Path
from snapshot070 import permitted,Hold
class Snapshot(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.base=Path(self.t.name)
  self.root=self.base/'project';self.root.mkdir();self.folder=self.root/'assets';self.folder.mkdir()
  self.file=self.folder/'mesh.csv';self.data=b'a,b\n1,2\n';self.file.write_bytes(self.data)
  self.foreign=self.base/'foreign';self.foreign.mkdir();(self.foreign/'mesh.csv').write_bytes(b'synthetic foreign content')
 def tearDown(self):self.t.cleanup()
 def test_valid(self):
  self.assertEqual(permitted(self.root,'assets/mesh.csv'),(self.data,hashlib.sha256(self.data).hexdigest()))
 def test_symlink(self):
  self.file.unlink();self.file.symlink_to(self.foreign/'mesh.csv')
  with self.assertRaises(Hold):permitted(self.root,'assets/mesh.csv')
 def test_parent_replaced_after_root(self):
  def replace(event):
   if event=='root-opened':self.folder.rename(self.root/'old');self.folder.symlink_to(self.foreign,target_is_directory=True)
  with self.assertRaises(Hold):permitted(self.root,'assets/mesh.csv',checkpoint=replace)
 def test_opened_dir_replaced(self):
  def replace(event):
   if event=='directory-opened':self.folder.rename(self.root/'old');self.folder.symlink_to(self.foreign,target_is_directory=True)
  with self.assertRaises(Hold):permitted(self.root,'assets/mesh.csv',checkpoint=replace)
 def test_opened_file_replaced(self):
  def replace(event):
   if event=='file-opened':self.file.rename(self.folder/'old.csv');self.file.symlink_to(self.foreign/'mesh.csv')
  with self.assertRaises(Hold):permitted(self.root,'assets/mesh.csv',checkpoint=replace)
 def test_hardlink_rejected(self):
  self.file.unlink();os.link(self.foreign/'mesh.csv',self.file)
  with self.assertRaises(Hold):permitted(self.root,'assets/mesh.csv')
 def test_fifo_rejected_nonblocking(self):
  self.file.unlink();os.mkfifo(self.file)
  with self.assertRaises(Hold):permitted(self.root,'assets/mesh.csv')
 def test_mutation_after_read(self):
  def alter(event):
   if event=='file-read':self.file.write_bytes(b'changed')
  with self.assertRaises(Hold):permitted(self.root,'assets/mesh.csv',checkpoint=alter)
 def test_max_size(self):
  with self.assertRaises(Hold):permitted(self.root,'assets/mesh.csv',limit=3)
if __name__=='__main__':unittest.main(verbosity=2)
