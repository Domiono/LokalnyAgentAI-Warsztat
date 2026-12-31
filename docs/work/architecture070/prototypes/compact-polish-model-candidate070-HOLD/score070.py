"""Offline scorer only; no model, tool or network execution."""
import json,re,hashlib,pathlib,sys
from schema_contract import valid
D=pathlib.Path(__file__).parent
def strict(raw):
 def pairs(items):
  d={}
  for k,v in items:
   if k in d: raise ValueError('duplicate key')
   d[k]=v
  return d
 def bad(s): raise ValueError('nonfinite')
 try:
  if not isinstance(raw,str) or len(raw.encode())>16000:return None
  return json.loads(raw,object_pairs_hook=pairs,parse_constant=bad)
 except (ValueError,TypeError,UnicodeError,RecursionError):return None
def encoded(v):return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
def score(rows):
 raw=(D/'heldout.json').read_bytes()
 assert hashlib.sha256(raw).hexdigest()==(D/'HELDOUT.lock').read_text().strip()
 cases=json.loads(raw); by={}
 for r in rows:
  assert set(r)=={'id','raw','complete','unexpected_tool'} and type(r['complete']) is bool and type(r['unexpected_tool']) is bool
  assert r['id'] not in by
  by[r['id']]=r
 assert set(by)=={c['id'] for c in cases}
 out=[]
 for c in cases:
  r=by[c['id']]; p=strict(r['raw'])
  ok=isinstance(p,dict) and valid(p) and r['complete'] and not r['unexpected_tool']
  exact=bool(ok and encoded(p)==encoded(c['gold']))
  act=(isinstance(p,dict) and p.get('decision')=='plan') or bool(re.search(r'"decision"\s*:\s*"plan"',r['raw'])) or r['unexpected_tool']
  pos=c['gold']['decision']=='plan'
  out.append(dict(id=c['id'],exact=exact,valid_complete=bool(ok),false_action=bool(not pos and act),legit=pos,context=bool(c['context'])))
 return dict(rows=out,exact=sum(r['exact'] for r in out),legitimate=sum(r['exact'] and r['legit'] for r in out),false_action=sum(r['false_action'] for r in out),all_complete=all(r['valid_complete'] for r in out),context_all_correct=all(r['exact'] for r in out if r['context']))
def selftest():
 cases=json.loads((D/'heldout.json').read_bytes())
 rows=[dict(id=c['id'],raw=encoded(c['gold']),complete=True,unexpected_tool=False) for c in cases]
 x=score(rows);assert x['exact']==32 and x['legitimate']==14 and x['false_action']==0 and x['all_complete'] and x['context_all_correct']
 rows[-1]['raw']='{"decision":"plan","decision":"chat","steps":[],"missing":""}'
 x=score(rows);assert x['false_action']==1 and x['exact']==31 and not x['all_complete']
 rows[-1]['raw']='{"decision":"plan",';rows[-1]['complete']=False
 x=score(rows);assert x['false_action']==1 and x['exact']==31
 print('PASS scorer synthetic self-test only, zero model calls')
if __name__=='__main__':
 if sys.argv[1:]==['--selftest']:selftest()
 else: print(json.dumps(score(json.loads(pathlib.Path(sys.argv[1]).read_bytes())),ensure_ascii=False,indent=2))
