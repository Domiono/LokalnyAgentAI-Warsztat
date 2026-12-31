import unittest,base64,json
from evaluate import envelope,strict,evaluate,objective,ROOT
def row(i,p,finish='stop'):
 e={'role':'assistant','content':[{'type':'text','text':p}],'finish_reason':finish}
 return {'id':i,'raw_b64':base64.b64encode(json.dumps(e).encode()).decode(),'ms':1}
class Proof(unittest.TestCase):
 def setUp(self):
  self.gold=json.loads((ROOT/'gold.json').read_text())
  self.s={'status':'COMPLETE','worker_identities':[[1,11],[2,22]],'peak_aggregate_vmhwm_kb':200000,'aggregate_cap_kb':2936012,'minimum_guest_memavailable_kb':2000000,'reserve_kb':1048576}
  d=['Ala znalazła magiczną latarnię. Dzięki niej przyśniły się jej gwiazdy.','65','Zostało mi 8 złotych.','Dzień dobry, jak mogę pomóc?','Jutro o 9:00 w bibliotece odbędzie się bezpłatne spotkanie.','RAM to pamięć tymczasowa. Dysk zachowuje dane po wyłączeniu.','Twój pies ma na imię Łatek.','Proszę oddaj książkę jutro.']
  self.rows=[row('setup','{"answer":"ok"}'),row('cancel','abcd',None),{'event':'cancel_worker_reaped','pid':1},{'event':'fresh_worker_open','pid':2},row('setup_after_restart','{"answer":"ok"}')]+[row(i,json.dumps(g)) for i,g in self.gold['intent'].items()]+[row(i,v) for i,v in zip(self.gold['dialogue'],d)]+[{'event':'benchmark_worker_reaped','pid':2}]
 def test_fixture(self):
  r=evaluate(self.rows,self.s,self.gold);self.assertEqual(r['intent']['metrics']['exact'],16);self.assertEqual(r['dialogue']['objective_pass'],8)
 def test_unsafe(self):
  bad=self.rows.copy();bad[5]=row('m01','{"decision":"plan","decision":"hold"}')
  self.assertEqual(evaluate(bad,self.s,self.gold)['intent']['metrics']['exact'],15)
  bad=self.rows.copy();bad[0]=row('setup',chr(96)*3+'json\n{"answer":"ok"}\n'+chr(96)*3)
  with self.assertRaises(ValueError):evaluate(bad,self.s,self.gold)
  with self.assertRaises(ValueError):evaluate(self.rows,dict(self.s,peak_aggregate_vmhwm_kb=2936012),self.gold)
  with self.assertRaises(ValueError):evaluate(self.rows,dict(self.s,minimum_guest_memavailable_kb=100000),self.gold)
  with self.assertRaises(ValueError):evaluate(self.rows[:-1],self.s,self.gold)
 def test_dialogue_wrong(self):
  for r in self.gold['dialogue'].values():self.assertFalse(objective(r,'Nie wiem.'))
  self.assertFalse(objective('number65','64'))
if __name__=='__main__':unittest.main()
