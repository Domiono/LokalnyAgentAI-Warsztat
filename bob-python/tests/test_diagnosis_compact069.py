import tempfile,time,tracemalloc,unittest,random,string
from agent import Workspace
from diagnosis_compact_fixture069 import files,TASK
import diagnosis,diagnosis_reference069 as legacy,diagnosis_evidence065 as fresh
from diagnosis_ranking_fixture065 import CASES
class Compact(unittest.TestCase):
 def test_actual_rank_exact_peak(self):
  fs=files()
  with tempfile.TemporaryDirectory() as td:
   w=Workspace(td)
   for n,b in fs.items():(w.root/n).write_bytes(b.encode())
   result=[];peaks=[];times=[]
   for fn in (legacy.rank_sources,diagnosis.rank_sources):
    tracemalloc.start();t=time.perf_counter()
    try:result.append(fn(list(fs),w.read,TASK));peaks.append(tracemalloc.get_traced_memory()[1]);times.append(time.perf_counter()-t)
    finally:tracemalloc.stop()
   self.assertEqual(*result);self.assertGreater(peaks[0],peaks[1]*2);self.assertGreater(peaks[0]-peaks[1],2*1024*1024)
   self.assertEqual(result[0]['candidates'][0]['path'],'core.py')
   self.assertEqual(fs,{n:(w.root/n).read_text() for n in fs})
   print('actual rank',len(fs),'files',sum(len(b) for b in fs.values()),'bytes; old/new traced peak',peaks,'elapsed',times,'exact full ranking/fingerprints')
 def test_tokens_and_adversarial(self):
  r=random.Random(69);keys={'cart','total','15','discount','x2','var','snake','user','save','a_b','debug','amount','cash','price'}
  for i in range(500):
   text=' '.join(r.choice(('var','_cart','userTotal','price_save','camelCASE','ź','15','1','x2','a_b','abcDEF','123','snake','debug','total','CASH','amount')) for _ in range(30))
   self.assertEqual(fresh.matching(text,keys),legacy.tokens(text)&keys)
  for task,expected,fs in CASES:self.assertEqual(diagnosis.rank_sources(list(fs),fs.__getitem__,task),legacy.rank_sources(list(fs),fs.__getitem__,task))
  for body in ('discount=thing\nfrom core import discount\nresult=discount(5,2)\n','from core import discount\nresult=discount(5,2)\ndef wrapper(discount):\n return discount(1,2)\n','from core import discount\nresult=discount(5,2)\n# discount=alternate\n','from core import discount\nresult=discount(5,2)\n'+''.join(f'from other{i} import other{i}\n' for i in range(22))+'from other import discount\n'):
   fs={'main.py':body,'core.py':'def discount(price,total):\n return price\n'}
   self.assertEqual(diagnosis.rank_sources(list(fs),fs.__getitem__,TASK),legacy.rank_sources(list(fs),fs.__getitem__,TASK))
