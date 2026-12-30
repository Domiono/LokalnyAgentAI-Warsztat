import tempfile,unittest
from pathlib import Path
from agent import Workspace
from call_find055 import request,calls,run
class CallFind(unittest.TestCase):
 def test_candidates(self):
  self.assertEqual(request("Znajdź wywołania funkcji Move w projekcie"),"Move")
  code='''"""
Move()
"""
def Move(): pass
Move(1); Move(2)
obj.Move (1)
# Move()
"Move()"
MoveMore()
async def Move(): pass
x=f"{Move()}"
'''
  self.assertEqual(calls(code,"Move"),([5,6],False))
  self.assertEqual(calls('static func Move():\n\tpass\nfunc test():\n\tMove()\n', 'Move'),([4],False))
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/'a.py';p.write_text(code);(Path(d)/'ignore.txt').write_text('Move()')
   r=run(Workspace(d),'Move');self.assertIn('Move: 2',r);self.assertIn('a.py:5',r);self.assertNotIn('ignore.txt',r);self.assertNotIn('a.py:8',r)
 def test_limits(self):
  self.assertEqual(calls('Move()\n'*5001,'Move')[0][-1],5000)
  self.assertTrue(calls('"""\nMove()','Move')[1])
