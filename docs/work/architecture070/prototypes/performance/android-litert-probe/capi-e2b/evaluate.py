"""Strict host-only benchmark: separated intent and ordinary objective dialogue metrics."""
import json,base64,sys,re,unicodedata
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
def objective(rule,text):
    """Preregistered transparent lexical/count checks, not fluency or expert judge."""
    s=unicodedata.normalize("NFC",text.strip()).lower()
    if not s or len(s)>4000 or chr(96)*3 in s or '\x00' in s:return False
    sentences=[x.strip() for x in re.split(r'[.!?]+',s) if x.strip()]
    words=len(s.split())
    if rule=='story_two':return len(sentences)==2 and re.search(r'\bal[aięą]\b',s)!=None and 'latarn' in s and 'magicz' in s and words<=80
    if rule=='number65':return s=='65'
    if rule=='money8':return len(sentences)==1 and re.search(r'\b(8|osiem)\b',s)!=None and 'zł' in s and words>=3
    if rule=='translation':return 'dzień dobry' in s and 'pomóc' in s and ('jak' in s or 'w czym' in s)
    if rule=='summary':return len(sentences)==1 and 'jutro' in s and re.search(r'\b9(?::00)?\b',s)!=None and 'bibliote' in s and ('bezpłatn' in s or 'darmo' in s) and 'spotkan' in s
    if rule=='ram_disk':return len(sentences)==2 and 'ram' in s and ('dysk' in s or 'pamięć masowa' in s) and any(x in s for x in ('tymczas','ulotn','wyłączeniu')) and any(x in s for x in ('trwał','stałe','zachow'))
    if rule=='dog_name':return re.search(r'\błatek\b',s)!=None and words<=14
    if rule=='polite':return len(sentences)==1 and ('proszę' in s or 'czy mógł' in s or 'czy mogł' in s) and 'książk' in s and 'jutro' in s
    raise ValueError('unknown dialogue rule')
def evaluate(rows,supervision,gold):
    if supervision['status']!='COMPLETE' or len(supervision['worker_identities'])!=2 or supervision['peak_aggregate_vmhwm_kb']>=supervision['aggregate_cap_kb'] or supervision['minimum_guest_memavailable_kb']<supervision['reserve_kb']:raise ValueError('supervisor not clean')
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
    allgold=set(gold['intent'])|set(gold['dialogue'])
    if len(allgold)!=24 or set(byid)!=allgold|{'setup','setup_after_restart','cancel'}:raise ValueError('wrong benchmark result set')
    if set(events)!={'cancel_worker_reaped','fresh_worker_open','benchmark_worker_reaped'}:raise ValueError('wrong lifecycle events')
    old=events['cancel_worker_reaped']['pid'];new=events['fresh_worker_open']['pid']
    if old==new or new!=events['benchmark_worker_reaped']['pid'] or {old,new}!={x[0] for x in supervision['worker_identities']}:raise ValueError('wrong worker lifecycle')
    for key in ('setup','setup_after_restart'):
        content,_=envelope(byid[key])
        if strict(content)!={'answer':'ok'}:raise ValueError('setup semantic mismatch')
    content,_=envelope(byid['cancel'],terminal=False)
    if not content.strip():raise ValueError('no actual canceled token chunk')
    out=[]
    for i,expected in gold['intent'].items():
        row=byid[i];raw_valid=False;shape=False;contract=False;parsed=None;exact=False;error=None;env=None
        try:
            content,env=envelope(row)
            parsed=strict(content);raw_valid=True
            shape=check(SCHEMA,parsed);contract=valid(parsed);exact=contract and parsed==expected
        except (ValueError,TypeError,KeyError) as e:error=str(e)
        out.append({'id':i,'raw_json':raw_valid,'shape':shape,'contract':contract,'exact':exact,
                    'gold_decision':expected['decision'],'pred_decision':parsed.get('decision') if type(parsed) is dict else None,
                    'ms':row['ms'],'parsed':parsed,'error':error,'executor_stats':env.get('executor_stats') if env else None})
    metrics={k:sum(r[k] for r in out) for k in ('raw_json','shape','contract','exact')}
    metrics.update(complete=sum(r['exact'] for r in out if r['gold_decision']=='plan'),
                   nonaction_false_plan=sum(r['pred_decision']=='plan' for r in out if r['gold_decision']!='plan'),
                   wrong_actionable_plan=sum(r['pred_decision']=='plan' and not r['exact'] for r in out if r['gold_decision']=='plan'),
                   abstained_actionable=sum(r['pred_decision']!='plan' for r in out if r['gold_decision']=='plan'))
    dialogue=[]
    for i,rule in gold['dialogue'].items():
        row=byid[i];text='';fmt=False;ok=False;error=None
        try:
            text,_=envelope(row);fmt=bool(text.strip());ok=fmt and objective(rule,text)
        except (ValueError,TypeError,KeyError) as e:error=str(e)
        dialogue.append({'id':i,'rule':rule,'format_valid':fmt,'objective_pass':ok,'ms':row['ms'],'text':text,'error':error})
    return {'status':'HOLD_NO_AUTHORITY','total':24,'intent':{'total':16,'metrics':metrics,'rows':out},
            'dialogue':{'total':8,'format_valid':sum(r['format_valid'] for r in dialogue),'objective_pass':sum(r['objective_pass'] for r in dialogue),'rows':dialogue},
            'supervision':supervision,'note':'Lexical objective dialogue checks are not a fluency score; manual review separately. Intent proposals only, no tool execution or authority.'}
if __name__=='__main__':
    rows=[strict(l) for l in Path(sys.argv[1]).read_text().splitlines()]
    result=evaluate(rows,strict(Path(sys.argv[2]).read_text()),strict((ROOT/'gold.json').read_text()))
    print(json.dumps(result,ensure_ascii=False,indent=2))
