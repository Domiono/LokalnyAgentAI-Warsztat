import tempfile,unittest,json
from pathlib import Path
from unittest.mock import patch
from agent import Workspace,Memory
from gui import State
from test_goal_flow068 import NoModel
import import_policy069 as p
from import_policy_fixture069 import *
class ImportPolicy(unittest.TestCase):
 def test_actual_different_task_and_draft(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td)
   for n,b in FILES.items():(root/n).write_bytes(b)
   m=Memory(str(root/'memory.sqlite'));w=Workspace(root);s=State(w,m,NoModel())
   try:
    for i,(q,e) in enumerate(STEPS):
     if i==2:
      m.db.close();m=Memory(str(root/'memory.sqlite'));s=State(w,m,NoModel())
     with patch('research.run',side_effect=AssertionError('network')):a=s.action('chat_send',{'text':q})['answer']
     self.assertIn(e,a,(i,q,a))
     if i>=4:self.assertEqual(len(w.pending),1)
     if i in (5,7):self.assertIn('rates_new',next(iter(w.pending.values()))['text'])
    self.assertEqual({n:(root/n).read_bytes() for n in FILES},FILES)
    self.assertEqual(json.loads(p.stored(s.chat)),{})
   finally:m.db.close()
 def test_independent_heldout_and_dynamic(self):
  s="""import pandas, numpy as np
from pandas.io import x
# from pandas import y
text='import pandas'
from .pandas import z
def f():
    import pandas as pd
    return __import__('pandas')
"""
  counts,unknown,rows=p.inspect(s,['pandas']);self.assertEqual(counts['pandas'],3);self.assertEqual(unknown,2)
  self.assertNotIn('text',str(rows));self.assertEqual(p.inspect('import pandas_extra\n',['pandas'])[0]['pandas'],0)
  self.assertIn('nowe jawne naruszenia 1',p.report('a.py',['pandas'],'import numpy\n','import pandas\n'))
  self.assertIsNone(p.request('Zapamietaj zakaz importu pandas w tym projekcie i usun'))
