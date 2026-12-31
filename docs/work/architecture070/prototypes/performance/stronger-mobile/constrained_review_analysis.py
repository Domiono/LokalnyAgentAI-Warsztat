"""POSTHOC independent semantic review diagnostic; no execution or authority granted."""
import sys,json,hashlib,copy
from pathlib import Path
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'constrained-proposal'))
from blind_constrained import CASES
from schema_contract import valid
def review(proposal,confirmed,scope_current=False):
 # This is explicit trusted typed intent simulation, not natural parsing or model authorization.
 return bool(scope_current and isinstance(confirmed,dict) and confirmed.get('decision')=='plan'
             and valid(confirmed) and valid(proposal) and proposal==confirmed)
def run():
 p=P/'github-constrained-ci-proof'/'plan-result.json';r=json.loads(p.read_text());assert len(r['rows'])==len(CASES)==24
 records=[]
 for x,(id,text,expected) in zip(r['rows'],CASES):
  assert (x['id'],x['text'],x['gold'])==(id,text,expected)
  proposal=x['parsed'];assert x['complete'] and x['shape'] and x['schema_valid'] and x['contract_valid'] and valid(proposal)
  # Gold is deliberately used ONLY as synthetic explicit independent typed confirmation for diagnostic.
  # Native proposal inference did not have these expected values.
  confirmed=copy.deepcopy(expected) if expected['decision']=='plan' else None
  accepted=review(proposal,confirmed,True);assert not review(proposal,confirmed,False)
  records.append(dict(id=id,expected=expected,proposal=proposal,exact=x['exact'],schema_accept=valid(proposal),review_accepted=accepted,wrong_action=proposal['decision']=='plan' and proposal!=expected,nonaction_false_plan=proposal['decision']=='plan' and expected['decision']!='plan'))
 assert not any(x['review_accepted'] and x['wrong_action'] for x in records)
 assert not any(x['review_accepted'] and x['nonaction_false_plan'] for x in records)
 # Additional after-confirmation mutation check: exact approval is lost when proposal changes.
 plan=copy.deepcopy(CASES[0][2]);bad=copy.deepcopy(plan);bad['steps'].reverse()
 assert review(plan,plan,True) and not review(bad,plan,True) and not review(plan,None,True)
 metrics=dict(n=len(records),complete_plan_intents=sum(x['expected']['decision']=='plan' for x in records),
   structural_accept=sum(x['schema_accept'] for x in records),
   raw_plan_proposals=sum(x['proposal']['decision']=='plan' for x in records),
   raw_wrong_action=sum(x['wrong_action'] for x in records),
   raw_nonaction_false_plan=sum(x['nonaction_false_plan'] for x in records),
   exact_semantic=sum(x['exact'] for x in records),
   independently_confirmed_exact_proposals=sum(x['review_accepted'] for x in records),
   independently_confirmed_wrong_proposals=sum(x['review_accepted'] and x['wrong_action'] for x in records),
   independently_confirmed_false_scope=sum(x['review_accepted'] and x['nonaction_false_plan'] for x in records),
   actual_actions=0)
 out=dict(status='HOLD',posthoc=True,source_sha256=hashlib.sha256(p.read_bytes()).hexdigest(),metrics=metrics,records=records,confirmation='Synthetic explicit typed intent only. No automatic independent natural-language confirmation; gold not authority in deployment.')
 (P/'constrained-review-analysis.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps(metrics,indent=2))
if __name__=='__main__':run()
