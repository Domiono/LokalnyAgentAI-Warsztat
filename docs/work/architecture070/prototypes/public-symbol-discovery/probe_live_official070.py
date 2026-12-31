"""Approved nonsensitive live smoke: one official Sphinx inventory, <=2 exact docs.
No search query sent, credentials, private text, general provider or redirect exception.
Outputs only provenance/counts and explicit unknown. This is not a universal research gate.
"""
import json,hashlib,time
from unittest.mock import patch
import docs_discovery,public_web,research,research_stop059,public_discovery070 as d
from coordinator070 import Criterion
from public_evidence070 import digest
from public_state_pilot070 import read_one,check_capture
ROOT='https://docs.python.org/3/'
QUESTION='Jak działa Python pathlib PurePath?'
def main():
  q=research.query(QUESTION)
  plan=d.Plan('public-inventory-smoke',1,1,QUESTION,q,'natural',(Criterion('c1','literal',('PurePath',)),),True)
  runner=d.Discovery(b'\x11'*32,plan,lambda x:x==digest(d.plan_record(plan)),enabled=True)
  result={'mode':'real_official_inventory','truth_verified':False,'inventory':'unavailable','candidates':[],'captures':[],'completion':'missing_criteria'}
  try:
    runner.current();final,raw=docs_discovery.fetch(ROOT)
    result['inventory']='retrieved';result['inventory_bytes']=len(raw);result['inventory_sha256']=hashlib.sha256(raw).hexdigest();result['final_root']=final
    # Rank the exact returned bytes; no second index GET or fixture substitution.
    with patch.object(docs_discovery,'fetch',lambda root:(final,raw) if root==ROOT else (_ for _ in ()).throw(ValueError('scope'))):
      found,roots=d.official_candidates(QUESTION,q)
    candidates=d.choose(found,allowed_roots=roots)[:2]
    result['candidates']=candidates
    for url in candidates:
      runner.candidates.append(url);runner.capture(url,None)
    values=runner.evidence()
    result['captures']=[{'url':r['body']['sources'][0]['url'],'raw_sha':r['body']['sources'][0]['raw_sha'],'rows':len(r['body']['sources'][0]['rows']),'receipt_sha':digest(r)} for r in runner.sources]
    result['attempts']=runner.attempts
    result['criteria']=[{'id':v['id'],'state':v['state'],'refs':[{'url':x['url'],'span_sha':x['ref']['span_sha'],'body_sha':x['ref']['body_sha']} for x in v['evidence']]} for v in values]
    result['completion']='observed_context_only' if runner.complete() else 'missing_criteria'
  except Exception as e:
    result['failure_type']=type(e).__name__
    if isinstance(e,OSError):result['errno']=e.errno
  print(json.dumps(result,ensure_ascii=False,sort_keys=True))
  # A blocked or incomplete live provider is a separate unavailable outcome,
  # never silently a successful source-quality gate.
  return 0 if result['inventory']=='retrieved' and result['captures'] else 2
if __name__=='__main__':raise SystemExit(main())
