import contextlib,hashlib,io,pathlib,tempfile,unittest,zipfile,zlib
from verify_native_proof import verify,MARKERS,RUNTIME,FIXTURE
from verify_standard_sdk import check_image
from provision_litert import unzip
class Proof(unittest.TestCase):
 def valid(self):return ('\n'.join(['worker_sha256='+'a'*64,'worker_bytes=12345','runtime_sha256='+RUNTIME,'fixture_sha256='+FIXTURE,'abi=x86_64','api=35','page_size=4096',*MARKERS])+'\n').encode()
 def test_valid(self):self.assertTrue(verify(self.valid(),'a'*64,'12345'))
 def test_holds(self):
  for old,new in [(b'api=35',b'api=34'),(b'resize [2,4]',b'resize [1,4]'),(b'model=null',b'model=notnull'),(b'page_size=4096',b'page_size=8192'),(b'worker_bytes=12345',b'worker_bytes=1'),(b'no trained weights',b'with weights')]:
   with self.subTest(old=old):
    with self.assertRaises(ValueError):verify(self.valid().replace(old,new,1),'a'*64,'12345')
  with self.assertRaises(ValueError):verify(self.valid()+b'PASS extra\n','a'*64,'12345')
class Image(unittest.TestCase):
 def setUp(self):
  self.t=tempfile.TemporaryDirectory();self.root=pathlib.Path(self.t.name);data={'source.properties':b'revision9 fixture','system.img':b'fake system image only','data/empty_data_disk':b'fake disk'}
  for n,b in data.items():f=self.root/n;f.parent.mkdir(exist_ok=True,parents=True);f.write_bytes(b)
  self.xml=self.root/'package.xml';self.xml.write_text('<repository><localPackage path="system-images;android-35;google_apis;x86_64"><revision><major>9</major></revision></localPackage></repository>')
  self.pins={'files':{n:len(b) for n,b in data.items()},'source_properties_sha256':hashlib.sha256(data['source.properties']).hexdigest(),'small_sha256':{},'zip_central_crc32':{n:f'{zlib.crc32(b):08x}' for n,b in data.items()}}
 def tearDown(self):self.t.cleanup()
 def test_valid(self):
  with contextlib.redirect_stdout(io.StringIO()):check_image(self.root,self.pins)
 def test_missing_xml(self):self.xml.unlink();self.assertRaises(ValueError,check_image,self.root,self.pins)
 def test_wrong_revision(self):self.xml.write_text(self.xml.read_text().replace('>9<','>8<'));self.assertRaises(ValueError,check_image,self.root,self.pins)
 def test_extra(self):(self.root/'foreign').write_text('hold');self.assertRaises(ValueError,check_image,self.root,self.pins)
 def test_crc(self):p=self.root/'system.img';p.write_bytes(b'X'+p.read_bytes()[1:]);self.assertRaises(ValueError,check_image,self.root,self.pins)
 def test_symlink(self):p=self.root/'system.img';p.unlink();p.symlink_to('/etc/hosts');self.assertRaises(ValueError,check_image,self.root,self.pins)
class Archive(unittest.TestCase):
 def test_valid_and_escape(self):
  with tempfile.TemporaryDirectory() as d:
   t=pathlib.Path(d);a=t/'valid.zip'
   with zipfile.ZipFile(a,'w') as z:z.writestr('folder/a',b'fixture')
   unzip(a,t/'out',{'members':1,'unpacked':7});self.assertEqual((t/'out/folder/a').read_bytes(),b'fixture')
   b=t/'bad.zip'
   with zipfile.ZipFile(b,'w') as z:z.writestr('../escape',b'bad')
   with self.assertRaises(ValueError):unzip(b,t/'badout',{'members':1,'unpacked':3})
if __name__=='__main__':unittest.main()
