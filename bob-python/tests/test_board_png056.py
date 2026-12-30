import unittest,tempfile,struct,zlib
from pathlib import Path
import gui,board_png056 as t
from png_alpha056 import decode
from alpha_fixture056 import ALPHA
from agent import Workspace,Memory
class NoModel:
 def complete(self,*a):raise AssertionError
def rgb():
 def c(k,d):return struct.pack('>I',len(d))+k+d+struct.pack('>I',zlib.crc32(k+d)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+c(b'IHDR',struct.pack('>IIBBBBB',2,1,8,2,0,0,0))+c(b'IDAT',zlib.compress(b'\0\x01\x02\x03\x04\x05\x06'))+c(b'IEND',b'')
class Board(unittest.TestCase):
 def test_board(self):
  out,w,h=t.board(ALPHA,rgb());self.assertEqual((w,h),(18,8))
  left=decode(ALPHA)[3];expected=b''.join(left[y*32:(y+1)*32]+b'\0'*32+(bytes([1,2,3,255,4,5,6,255]) if y==0 else b'\0'*8) for y in range(8))
  self.assertEqual(decode(out)[3],expected)
  with self.assertRaises(ValueError):t.board(ALPHA,rgb()[:-12])
 def test_route(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/'alpha.png').write_bytes(ALPHA);(root/'rgb.png').write_bytes(rgb());m=Memory(':memory:');s=gui.State(Workspace(root),m,NoModel())
   r=s.action('chat_send',{'text':'Zestaw obrazy alpha.png i rgb.png obok siebie'});self.assertIn('18 × 8',r['answer']);self.assertIn('photo_image',r)
   self.assertEqual((root/'alpha.png').read_bytes(),ALPHA);self.assertEqual((root/'rgb.png').read_bytes(),rgb());m.db.close()
