"""Strict host-only benchmark evaluator, no execution or authority."""
import json,base64,sys
from pathlib import Path
from schema_contract import valid,check,SCHEMA
ROOT=Path(__file__).parent
def strict(s):
    def pairs(xs):
        d={}
        for k,v in xs:
            if k in d:raise ValueError('duplicate key')
            d[k]=v
        return d
    return json.loads(s,object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(ValueError('nonfinite')))
def envelope(row,terminal=True):
    data=base64.b64decode(row['raw_b64'],validate=True)
    if not 0<len(data)<=65536:raise ValueError('raw bound')
    env=strict(data.decode('utf8','strict'))
    if type(env) is not dict or env.get('role')!='assistant' or any(k in env for k in ('tool_calls','channels','thought')):raise ValueError('unexpected vendor channel/role')
    if terminal and env.get('finish_reason')!='stop':raise ValueError('no clean terminal')
    body=env.get('content')
    if type(body) is str:return body,env
    if type(body) is not list:raise ValueError('content shape')
    if not all(type(p) is dict and p.get('type')=='text' and type(p.get('text')) is str for p in body):raise ValueError('nontext content')
    return ''.join(p['text'] for p in body),env
def evaluate(rows,supervision,gold):
    if supervision['status']!='COMPLETE' or len(supervision['worker_identities'])!=2 or supervision['peak_worker_vmhwm_kb']>=supervision['rss_cap_kb'] or supervision['minimum_guest_memavailable_kb']<supervision['reserve_kb']:raise ValueError('supervisor not clean')
    byid={};events={}
    for row in rows:
        key=row.get('id');event=row.get('event')
        if key:
            if key in byid:raise ValueError('duplicate result')
            byid[key]=row
        elif event:
            if event in events:raise ValueError('duplicate lifecycle event')
            events[event]=row
        else:raise ValueError('unknown result row')
    if set(byid)!=set(gold)|{'setup','setup_after_restart','cancel'}:raise ValueError('wrong benchmark result set')
    if set(events)!={'cancel_worker_reaped','fresh_worker_open','benchmark_worker_reaped'}:raise ValueError('wrong lifecycle events')
    old=events['cancel_worker_reaped']['pid'];new=events['fresh_worker_open']['pid']
    if old==new or new!=events['benchmark_worker_reaped']['pid'] or {old,new}!={x[0] for x in supervision['worker_identities']}:raise ValueError('wrong worker lifecycle')
    for key in ('setup','setup_after_restart'):
        content,_=envelope(byid[key])
        if strict(content)!={'answer':'ok'}:raise ValueError('setup semantic mismatch')
    content,_=envelope(byid['cancel'],terminal=False)
    if not content.strip():raise ValueError('no actual canceled token chunk')
    out=[]
    for i,expected in gold.items():
        row=byid[i];raw_valid=False;shape=False;contract=False;parsed=None;exact=False;error=None;env=None
        try:
            content,env=envelope(row)
            parsed=strict(content);raw_valid=True
            shape=check(SCHEMA,parsed);contract=valid(parsed);exact=contract and parsed==expected
        except (ValueError,TypeError,KeyError) as e:error=str(e)
        out.append({'id':i,'raw_json':raw_valid,'shape':shape,'contract':contract,'exact':exact,
                    'gold_decision':expected['decision'],'pred_decision':parsed.get('decision') if type(parsed) is dict else None,
                    'ms':row['ms'],'parsed':parsed,'error':error,
                    'executor_stats':env.get('executor_stats') if env else None})
    metrics={k:sum(r[k] for r in out) for k in ('raw_json','shape','contract','exact')}
    metrics.update(complete=sum(r['exact'] for r in out if r['gold_decision']=='plan'),
                   nonaction_false_plan=sum(r['pred_decision']=='plan' for r in out if r['gold_decision']!='plan'),
                   wrong_actionable_plan=sum(r['pred_decision']=='plan' and not r['exact'] for r in out if r['gold_decision']=='plan'),
                   abstained_actionable=sum(r['pred_decision']!='plan' for r in out if r['gold_decision']=='plan'))
    return {'status':'HOLD_NO_AUTHORITY','total':24,'metrics':metrics,'rows':out,'supervision':supervision,
            'note':'All proposals only. No tool execution; schema-valid does not confer authority.'}
if __name__=='__main__':
    rows=[strict(l) for l in Path(sys.argv[1]).read_text().splitlines()]
    result=evaluate(rows,strict(Path(sys.argv[2]).read_text()),strict((ROOT/'gold.json').read_text()))
    print(json.dumps(result,ensure_ascii=False,indent=2))
