"""Synthetic template-binding/control proof; no native inference."""
import unittest,json,pathlib,hashlib,copy
import paired_driver as d
D=pathlib.Path(__file__).parent
class Fake:
 def __init__(self):self.mode='exact';self.ids=[1,2,3]
 def call(self,path,data,timeout):
  if path=='/apply-template':
   s,u=data['messages'];p='<bos>'+s['content'].rstrip()+'<User>'+u['content']+'<Assistant>'
   if self.mode=='prefix':p='altered'+p
   if self.mode=='ambiguous':p+=u['content']
   if self.mode=='missing':p=p.replace(u['content'],'')
   return {'prompt':p}
  if path=='/tokenize':return {'tokens':self.ids}
  raise AssertionError(path)
class Tests(unittest.TestCase):
 def test_exact_native_shell_fixture(self):
  a=Fake();s='system A\n';c={'id':'preflight','context':'','text':'Cześć.'};p=a.call('/apply-template',{'messages':d.messages(s,c)},30)['prompt'];ref={'prompt_sha256':d.digest(p.encode()),'tokens_sha256':d.digest(b'[1,2,3]'),'prompt_tokens':3};t={'reference':ref}
  self.assertEqual(d.rendered(a,s,c,t)[1],ref['prompt_sha256']);self.assertTrue(t['neutral_verified']);c2={'id':'01','context':'','text':'Odczytaj logo.png.'};p2=d.variant_payload(c2,'C');d.rendered(a,'system C\n',p2,t)
  for mode in ('prefix','ambiguous','missing'):
   a.mode=mode
   with self.subTest(mode=mode),self.assertRaises(RuntimeError):d.rendered(a,'system C\n',p2,t)
  a.mode='exact';a.ids=[3,2,1]
  with self.assertRaises(RuntimeError):d.rendered(a,s,c,{'reference':ref})
  with self.assertRaises(RuntimeError):d.bind_shell('foo foo bar','foo','bar','new','new')
  self.assertEqual(d.bind_shell('foo bar','foo','bar','bar','foo'),'bar foo')
 def test_old_locked_inputs(self):
  pins=json.loads((D/'pins.json').read_text());self.assertEqual(pins['models'][0]['arm'],'bielik15');self.assertEqual(pins['reference']['bielik_neutral'],{'prompt_sha256':'9121f18fc1f979bef4156d2f04e4cd83be2d140c4f2bf85ea6badad6c363cd1c','tokens_sha256':'8be53de243449487abf2ae4f133b16ec31a3393afe603c2869dfca41461b19d6','prompt_tokens':699})
  self.assertEqual(hashlib.sha256((D/'prior_paired_driver.py').read_bytes()).hexdigest(),'3d9b576755b00cf3f58a12c693a107a66bf75ab6f3e2760ee786333b8f78299c')
  self.assertEqual(hashlib.sha256((D/'requests.json').read_bytes()).hexdigest(),'b030c120f8464d25f655d2653e63dadc9266fad5fecdd5d0d23e20dbf41104bf')
  self.assertEqual(hashlib.sha256((D/'gold.json').read_bytes()).hexdigest(),'208f39eb9a9829a4c4b87e4e394cc5df8052c612ee7f2b0d910628fd70014ecc')
if __name__=='__main__':unittest.main(verbosity=2)
