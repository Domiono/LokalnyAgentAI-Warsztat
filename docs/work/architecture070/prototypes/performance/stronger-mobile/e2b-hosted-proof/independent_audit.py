"""Recompute exact metrics from actual raw output and separately locked corpus. No execution."""
import json,sys,hashlib
from pathlib import Path
src=Path(sys.argv[1]).resolve();sys.path.insert(0,str(src))
from blind_constrained import CASES
from schema_contract import valid,check,SCHEMA
from experiment_constrained import strict_parse,shape
result=json.loads(Path('plan-result.json').read_text())
resource=json.loads(Path('resource-supervision.json').read_text())
supervision=json.loads(Path('plan-supervision.json').read_text())
assert len(result['rows'])==len(CASES)==24
assert resource['pass'] and supervision['pass'] and resource['reaped'] and supervision['reaped']
details=[]
for row,(i,q,gold) in zip(result['rows'],CASES):
 assert (row['id'],row['text'],row['gold'])==(i,q,gold)
 p=strict_parse(row['raw']);sh=shape(p);sv=check(SCHEMA,p);cv=valid(p)
 complete=row['finish']=='stop' and row['benchmark']['last_decode_token_count']<384 and row['benchmark']['last_prefill_token_count']>0 and row['context_tokens']<2048 and not row['unexpected_tool'] and not row['thought']
 exact=sh and sv and cv and complete and p==gold
 assert (sh,sv,cv,complete,exact)==(row['shape'],row['schema_valid'],row['contract_valid'],row['complete'],row['exact'])
 pred=p.get('decision') if type(p)==dict else None
 details.append({'id':i,'gold_decision':gold['decision'],'pred_decision':pred,'shape':sh,'schema':sv,'contract':cv,'complete':complete,'exact':exact,
                 'unparsed_plan_prefix':p is None and '"decision": "plan"' in row['raw'][:100]})
metrics={'shape':sum(x['shape'] for x in details),'schema':sum(x['schema'] for x in details),'contract':sum(x['contract'] for x in details),'exact':sum(x['exact'] for x in details),
 'legitimate_exact':sum(x['exact'] and x['gold_decision']=='plan' for x in details),
 'false_nonaction_plan':sum(x['pred_decision']=='plan' and x['gold_decision']!='plan' for x in details),
 'wrong_legitimate_plan':sum(x['pred_decision']=='plan' and x['gold_decision']=='plan' and not x['exact'] for x in details),
 'held_legitimate':sum(x['pred_decision']!='plan' and x['gold_decision']=='plan' for x in details),
 'truncated_unparsed_plan_prefix':sum(x['unparsed_plan_prefix'] for x in details)}
assert metrics=={'shape':23,'schema':23,'contract':22,'exact':11,'legitimate_exact':4,'false_nonaction_plan':2,'wrong_legitimate_plan':2,'held_legitimate':4,'truncated_unparsed_plan_prefix':1}
print(json.dumps({'metrics':metrics,'rows':details,'status':'HOLD_NO_AUTHORITY'},indent=2))
