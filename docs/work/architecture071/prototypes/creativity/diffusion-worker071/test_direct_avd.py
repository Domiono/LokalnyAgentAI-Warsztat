import hashlib,pathlib,tempfile,unittest
from create_direct_avd import create,IMAGE_PATH,NAME
class Direct(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.t.name).resolve();self.sdk=self.root/'sdk';self.avd=self.root/'android-avd';self.avd.mkdir();self.image=self.sdk/IMAGE_PATH;self.image.mkdir(parents=True)
  props=b'Pkg.Revision=9\nAndroidVersion.ApiLevel=35\nSystemImage.Abi=x86_64\nSystemImage.TagId=google_apis\n'
  (self.image/'source.properties').write_bytes(props);(self.image/'system.img').write_bytes(b'fake fixture only');(self.image/'data').mkdir();(self.image/'data/empty_data_disk').write_bytes(b'fixture')
  self.pins={'source_properties_sha256':hashlib.sha256(props).hexdigest(),'files':{'source.properties':len(props),'system.img':17,'data/empty_data_disk':7}}
 def tearDown(self):self.t.cleanup()
 def run_create(self):return create(self.root,self.sdk,self.avd,self.pins)
 def test_valid(self):
  self.run_create();ini=(self.avd/(NAME+'.ini')).read_text();config=(self.avd/(NAME+'.avd')/'config.ini').read_text();self.assertIn(f'path={self.avd}/{NAME}.avd',ini);self.assertIn(f'image.sysdir.1={self.image}/',config);self.assertFalse((self.image/'package.xml').exists());self.assertNotIn('hw.device.hash2',config)
 def test_existing(self):
  (self.avd/'foreign').write_text('keep');self.assertRaises(ValueError,self.run_create);self.assertEqual((self.avd/'foreign').read_text(),'keep')
 def test_wrong_size(self):
  (self.image/'system.img').write_bytes(b'short');self.assertRaises(ValueError,self.run_create)
 def test_symlink(self):
  (self.image/'system.img').unlink();(self.image/'system.img').symlink_to('/etc/hosts');self.assertRaises(ValueError,self.run_create)
 def test_wrong_hash(self):
  p=self.image/'source.properties';p.write_bytes(p.read_bytes().replace(b'35',b'34'));self.assertRaises(ValueError,self.run_create)
 def test_unexpected_package(self):
  (self.image/'package.xml').write_text('not permitted');self.assertRaises(ValueError,self.run_create)
 def test_wrong_scope(self):self.assertRaises(ValueError,create,self.root,self.sdk,self.image,self.pins)
if __name__=='__main__':unittest.main()
