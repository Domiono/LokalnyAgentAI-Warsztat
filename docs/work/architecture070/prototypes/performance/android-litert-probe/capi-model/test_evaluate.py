import unittest,base64,json
from evaluate import envelope,strict,evaluate,ROOT
def row(i,p,finish='stop'):
 e={'role':'assistant','content':[{'type':'text','text':p}],'finish_reason':finish}
 return {'id':i,'raw_b64':base64.b64encode(json.dumps(e).encode()).decode(),'ms':1}
class Proof(unittest.TestCase):
 def setUp(self):
  self.gold=json.loads((ROOT/'gold.json').read_text())
  self.s={'status':'COMPLETE','worker_identities':[[1,11],[2,22]],'peak_worker_vmhwm_kb':100000,'rss_cap_kb':3984588,'minimum_guest_memavailable_kb':2000000,'reserve_kb':1048576}
  self.rows=[row('setup','{"answer":"ok"}'),row('cancel','abcd',None),{'event':'cancel_worker_reaped','pid':1},{'event':'fresh_worker_open','pid':2},row('setup_after_restart','{"answer":"ok"}')]+[row(i,json.dumps(g)) for i,g in self.gold.items()]+[{'event':'benchmark_worker_reaped','pid':2}]
 def test_fixture(self):self.assertEqual(evaluate(self.rows,self.s,self.gold)['metrics']['exact'],24)
 def test_unsafe(self):
  bad=self.rows.copy();bad[5]=row('a01','{"decision":"plan","decision":"hold"}')
  self.assertEqual(evaluate(bad,self.s,self.gold)['metrics']['exact'],23)
  bad=self.rows.copy();bad[0]=row('setup','```json\n{"answer":"ok"}\n```')
  with self.assertRaises(ValueError):evaluate(bad,self.s,self.gold)
  with self.assertRaises(ValueError):evaluate(self.rows,dict(self.s,peak_worker_vmhwm_kb=3984588),self.gold)
  with self.assertRaises(ValueError):evaluate(self.rows,dict(self.s,minimum_guest_memavailable_kb=100000),self.gold)
  with self.assertRaises(ValueError):evaluate(self.rows[:-1],self.s,self.gold)
if __name__=='__main__':unittest.main()
