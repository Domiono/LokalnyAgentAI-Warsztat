"""Optional root-only comparison of exact pure released parser on same blind split."""
import argparse,pathlib,json
from split_lock import read_blind,read_gold,digest,must,LABELS
from study_core import ACTION
def run(blind,gold,raw):
 b=read_blind(blind);g=read_gold(gold,b);p=json.loads(pathlib.Path(raw).read_text());must(p['requests_sha256']==digest(blind) and p['authority'] is False and p['execution'] is False and [x['id'] for x in p['rows']]==[x['id'] for x in b],'parser receipt identity')
 out={}
 for k in ('audit066','intent_fallback','current_parser'):
  rows=[]
  for x,y in zip(b,p['rows']):
   v=y[k];must(v in LABELS,'label');goal=g[x['id']];rows.append({'id':x['id'],'category':v,'gold':goal,'exact':v==goal,'false_action':v in ACTION and goal not in ACTION,'context':bool(x['context'])})
  out[k]={'exact':sum(x['exact'] for x in rows),'actionable_exact':sum(x['exact'] and x['gold'] in ACTION for x in rows),'false_action':sum(x['false_action'] for x in rows),'context_exact':sum(x['exact'] and x['context'] for x in rows),'context_consumed':False,'rows':rows}
 return {'schema':'pure_parser_recognition_only','methods':out,'authority':False,'completed_tasks':0}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('blind');p.add_argument('gold');p.add_argument('raw');p.add_argument('output');a=p.parse_args();pathlib.Path(a.output).write_text(json.dumps(run(a.blind,a.gold,a.raw),ensure_ascii=False,indent=2)+'\n')
