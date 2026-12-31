from public_evidence070 import *
import copy,unittest
class Tests(unittest.TestCase):
 def setUp(self):
  self.k=b'k'*32;self.u=('https://a.example.org/doc','https://b.example.org/doc')
  self.a=CaptureAuthority('project-demo','Ile waży Vela?','Vela',self.u,True)
  self.x=Capture(self.u[0],self.u[0],'<title>TRAP</title><p hidden>SECRET</p><p>Masa Vela bez baterii wynosi 5 kg w obudowie.</p><p>Zażółć 😀 nadal bez baterii.</p>'.encode())
  self.y=Capture(self.u[1],self.u[1],b'<p>Masa Vela bez baterii wynosi 7 kg w obudowie.</p><p>Masa Vela z baterii wynosi 9 kg w obudowie.</p>')
  self.r=capture(self.k,self.a,[self.x,self.y],1);self.re=ReuseAuthority('project-demo','Vela','Skad ta liczba?',digest(self.r),False,True)
 def test_capture(self):
  self.assertEqual(self.r['body']['sources'][0]['rows'],['Masa Vela bez baterii wynosi 5 kg w obudowie.','Zażółć 😀 nadal bez baterii.'])
 def test_context_conflict(self):
  proof=span(self.r,0,1,7,8);self.assertEqual(proof['span_sha'],digest('😀'));res=reuse(self.k,self.re,self.r,[proof],2)
  self.assertFalse(res['truth_verified']);self.assertEqual(res['observation'],'historical_conflict');self.assertEqual(len(res['conflicts']),1);self.assertIn('bez baterii',res['items'][0]['context'])
 def test_tamper(self):
  bad=copy.deepcopy(self.r);bad['body']['sources'][0]['rows'][0]='tamper'
  with self.assertRaises(ValueError):reuse(self.k,self.re,bad,[span(self.r,0,0,0,5)],2)
 def test_authority(self):
  p=[span(self.r,0,0,0,5)]
  for a,t,key in ((self.re,TTL_MS+1,self.k),(self.re,2,b'x'*32),(ReuseAuthority('other','Vela','why',digest(self.r),False,True),2,self.k),(ReuseAuthority('project-demo','Vela','why',digest(self.r),True,True),2,self.k)):
   with self.assertRaises(ValueError):reuse(key,a,self.r,p,t)
 def test_reject(self):
  with self.assertRaises(ValueError):capture(self.k,self.a,[Capture(self.u[0],self.u[1],self.x.raw)],1)
  with self.assertRaises(ValueError):body(b'<p hidden hidden="false">TRAP</p>',self.u[0])
  r=span(self.r,0,0,0,5);r['span_sha']='0'*64
  with self.assertRaises(ValueError):reuse(self.k,self.re,self.r,[r],2)
  with self.assertRaises(ValueError):span(self.r,99,0,0,5)
if __name__=='__main__':unittest.main(verbosity=2)
