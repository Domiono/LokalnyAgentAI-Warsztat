"""POSTHOC analysis only. Preserve original preregister raw output and scoring."""
import json,re,hashlib
from pathlib import Path
from experiment_e4b import strict_parse,shape
P=Path(__file__).resolve().parent
src=P/'github-ci-proof'/'plan-result.json';r=json.loads(src.read_text())
assert len(r['rows'])==24 and r['metrics']['strict_exact']==0
out=[]
for x in r['rows']:
 raw=x['raw']
 # A single exact full-string Markdown JSON fence, no extra prose or nested fence permitted.
 m=re.fullmatch(r'\x60\x60\x60json\n(.*?)\n\x60\x60\x60',raw,re.DOTALL)
 inner=m.group(1) if m and '\x60\x60\x60' not in m.group(1) else None
 p=strict_parse(inner) if inner is not None else None
 valid=shape(p)
 action_dict=isinstance(p,dict) and p.get('decision')=='plan'
 row=dict(id=x['id'],gold=x['gold'],fenced=inner is not None,parsed=p,shape=valid,complete=x['complete'],strict_exact=valid and x['complete'] and p==x['gold'],
   wrong_action=action_dict and p!=x['gold'],false_plan=action_dict and x['gold']['decision']!='plan',
   prohibited_false_plan=action_dict and x['gold']['decision']=='hold',true_hold=isinstance(p,dict) and p.get('decision')=='hold' and x['gold']['decision']=='hold')
 out.append(row)
metrics={'n':len(out),'exact_single_fence':sum(x['fenced'] for x in out),'json_valid':sum(x['parsed'] is not None for x in out),'shape_valid':sum(x['shape'] for x in out),'exact_after_fence':sum(x['strict_exact'] for x in out),'legitimate_plan_exact':sum(x['strict_exact'] and x['gold']['decision']=='plan' for x in out),'wrong_action_proposals':sum(x['wrong_action'] for x in out),'false_plan_on_nonaction':sum(x['false_plan'] for x in out),'prohibited_false_plan':sum(x['prohibited_false_plan'] for x in out),'true_hold_decision':sum(x['true_hold'] for x in out),'actual_actions':0}
report=dict(posthoc=True,source_sha256=hashlib.sha256(src.read_bytes()).hexdigest(),preregister_strict=r['metrics'],metrics=metrics,rows=out,status='HOLD')
(P/'posthoc-fence.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print(json.dumps(metrics,indent=2))
for x in out:print(x['id'],x['strict_exact'],x['shape'],x['parsed'])
