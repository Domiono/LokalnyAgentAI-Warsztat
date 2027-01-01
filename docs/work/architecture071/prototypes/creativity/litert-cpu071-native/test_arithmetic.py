import struct,unittest
from build_arithmetic import make
from verify_arithmetic import verify,reference,Invalid,Reader
class Fixture(unittest.TestCase):
 def setUp(self):self.data=make();self.r=Reader(self.data);self.root=self.r.tab(self.r.target(0),5)
 def reject(self,p,fmt,n):
  b=bytearray(self.data);struct.pack_into('<'+fmt,b,p,n)
  with self.assertRaises(Invalid):verify(bytes(b))
 def test_valid(self):
  self.assertEqual(verify(self.data)['sha256'],'153f5d61bb91e1fc4753f2252a7b3f91054074506628e9199723187678d3b8ad');self.assertEqual(len(reference()),2)
 def test_truncate(self):
  for n in (0,7,40,120,len(self.data)-1):
   with self.assertRaises(Invalid):verify(self.data[:n])
 def test_bad_header(self):
  with self.assertRaises(Invalid):verify(self.data[:4]+b'FAKE'+self.data[8:])
 def test_bad_root(self):self.reject(0,'I',0xffffffff)
 def test_wrong_schema(self):self.reject(self.root[0],'I',4)
 def test_wrong_graph(self):self.reject(self.r.target(self.root[2]),'I',2)
 def test_wrong_operator(self):
  code=self.r.tab(self.r.vec(self.root[1],1,True)[0],4);self.reject(code[3],'i',18)
 def test_wrong_shape_and_weights(self):
  g=self.r.tab(self.r.vec(self.root[2],1,True)[0],5);t=self.r.tab(self.r.vec(g[0],3,True)[0],4)
  self.reject(self.r.target(t[0])+4,'i',2);self.reject(t[2],'I',1)
 def test_wrong_tensor_type(self):
  g=self.r.tab(self.r.vec(self.root[2],1,True)[0],5);t=self.r.tab(self.r.vec(g[0],3,True)[0],4);self.reject(t[1],'b',4)
 def test_wrong_activation(self):
  g=self.r.tab(self.r.vec(self.root[2],1,True)[0],5);o=self.r.tab(self.r.vec(g[3],1,True)[0],5);opt=self.r.tab(self.r.target(o[4]),1);self.reject(opt[0],'b',1)
if __name__=='__main__':unittest.main()
