"""Independent exact synthetic request, durable pair, and lifecycle evidence verifier."""
import json,sys,hashlib,xml.etree.ElementTree as ET,re
from pathlib import Path
p=Path(sys.argv[1])/'gated'
load=lambda n:json.loads((p/n).read_text())
calls=load('calls.json');receipts=load('receipts.json');assert load('transport-errors.json')==[]
expected=['direct','retry','room','limit','hidden','writing','cancel'];assert [r['mode'] for r in receipts]==expected
assert set(x['mode'] for x in calls)==set(expected)
assert len({r['app_pid'] for r in receipts})==1 and len({r['owner'] for r in receipts[:-1]})==1 and receipts[0]['owner'] is not None and receipts[-1]['owner'] is None
b=[]
for i,r in enumerate(receipts):
 c=[x for x in calls if x['mode']==r['mode']];completions=[x['body'] for x in c if x['path']=='/v1/chat/completions'];h=r['history'];assert len(h)==2*(i+1) and h[:-2]==b and h[-2]['role']=='user' and h[-1]['role']=='assistant'
 assert len(completions)==(2 if r['mode'] in ('retry','limit','cancel') else 1);assert all(x['messages'][-1]=={'role':'user','content':h[-2]['content']} for x in completions)
 assert completions[0]['max_tokens']==(900 if r['mode']=='writing' else 320)
 assert r['selected']=='bielik-15b-chat.gguf' and r['synthetic_bytes_sha256']==hashlib.sha256(b'GGUF-QA-SYNTHETIC-NOT-MODEL').hexdigest()
 assert (h[-1].get('anchor',{}).get('kind')=='interrupted_generation')==(r['mode'] not in ('direct','retry'))
 assert 'Niepelny fragment QA bez wyniku.' not in h[-1]['content'] and 'QA NEVER PUBLISH' not in h[-1]['content']
 if len(completions)==2:
  a,d=completions;assert d['max_tokens']==640 and dict(d,max_tokens=320)==a
  first=next(j for j,x in enumerate(c) if x['path']=='/v1/chat/completions');assert [x['path'] for x in c[first:]]==['/v1/chat/completions','/apply-template','/tokenize','/v1/chat/completions'];assert c[first+1]['body']==a and json.loads(c[first+2]['body']['content'])==a['messages']
 if r['mode']=='room':assert [x['path'] for x in c][-3:]==['/v1/chat/completions','/apply-template','/tokenize']
 if r['mode']=='hidden':assert c[-1]['path']=='/v1/chat/completions'
 if r['mode']=='retry':assert {'role':'user','content':b[0]['content']} in completions[0]['messages'] and {'role':'assistant','content':b[1]['content']} in completions[0]['messages'];assert h[-1]['content']=='Odpowiedz QA po jednej ponownej probie.'
 # Actual visible result or status, not merely history file.
 text=' '.join(x.get('text','') for x in ET.parse(p/(r['mode']+'-result.xml')).iter('node'));assert h[-1]['content'][:32] in text,r['mode']
 b=h
assert load('last-state.json')=={'history':b,'selected':'bielik-15b-chat.gguf'}
trace=(p/'lifecycle.log').read_text();assert trace.count('QA_SPAWN alive=true')==1
hidden=re.findall(r'QA_HIDDEN epoch=(\d+)',trace);returned=re.findall(r'QA_VISIBLE epoch=(\d+) return=true',trace);assert hidden and any(a in returned for a in hidden)
assert any('Jedna ponowna próba z większym miejscem na odpowiedź' in x.get('text','') for x in ET.parse(p/'retry-progress.xml').iter('node'))
assert (Path(sys.argv[1])/'gated-crash.log').stat().st_size==0
print(json.dumps({'status':'PASS_EXACT_NATIVE_OUTPUT073','seven_exact_durable_pairs':True,'same_prompt_bounded_retry':True,'no_room_second_length_writing_hidden_cancel_held':True,'same_owner_home_return_and_final_reap':True,'actual_UI_loopback_synthetic_counts_no_weights':True},sort_keys=True))
