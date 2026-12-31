"""Synthetic full-index audit, no rendering or third-party assets."""
import random
def files():
 # All 1..3 positive indices may be forward, negative indices are local.
 face='f 1/1/1 2/2/2 3/3/3 1//1 2/2/2 3/3/3\n'
 large=face*20000+'f -1/-1/-1 2 3\n'+'v 0 0 0\nvt 0 0\nvn 0 0 1\n'*3+face*1000+'f -3/-3/-3 -2/-2/-2 -1/-1/-1\nf 0 1 2\nf 4 1 2\nl 1 2\nv NaN 0 0\n'
 # Last invalid declaration contributes to v count, exactly as original.
 small='\ufefff 1//1 2/2/2 3/3/3\nf -1 1 2\nv 0 0 0\nv 0 0 0\nv 0 0 0\nvt 0\nvt 0\nvt 0\nvn 0 0 1\nvn 0 0 1\nvn 0 0 1\nf -3 -2 -1\nf 1/ 2 3\nf 1///1 2 3\nf 1 2\nf -4 1 2\nf 1 2 999999999\n'
 rng=random.Random(69);cases={}
 for i in range(80):
  parts=['v 0 0 0\n','vt 0\n','vn 0 0 1\n','v 1e309 0 0\n','f 1//1 2/2/2 -1\n','f 0 1 2\n','f 4 5 6\n','f -1 -2 -3\n','f 1/ 2 3\n','l 1 2\n','# comment\n']
  cases[f'case{i:02}.obj']=('v 0 0 0\n'+''.join(rng.choices(parts,k=100))).encode()
 return {'large.obj':large.encode(),'small.obj':small.encode(),'bad.obj':b'# not geometry\n',**cases}
if __name__=='__main__':
 import sys
 from pathlib import Path
 p=Path(sys.argv[1]);p.mkdir(parents=True,exist_ok=True)
 for n,b in files().items():(p/n).write_bytes(b)
