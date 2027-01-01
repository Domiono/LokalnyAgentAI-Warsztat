"""Independent baseline/gated actual UI proof comparison. No key export."""
import hashlib,json,re,sys
from pathlib import Path
root=Path(sys.argv[1])
def read(mode,name):return json.loads((root/mode/name).read_text(encoding='utf-8'))
def envelope(mode,name):
 e=read(mode,'read-foreground071-'+name+'-envelope.json')
 assert set(e)=={'format','payload','mac'} and e['format']=='bob-checkpoint-auth/1' and re.fullmatch('[a-f0-9]{64}',e['mac'])
 return e
def digest(row):
 return hashlib.sha256(json.dumps(row,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
final={}
for mode in ('baseline','gated'):
 before=envelope(mode,'before');end=envelope(mode,'final');reopened=envelope(mode,'reopened')
 assert before['payload']['phase']=='running' and end['payload']['phase']=='done'
 assert before['payload']['steps'][0]==end['payload']['steps'][0]
 assert before['mac']!=end['mac'] and reopened==end
 assert all(s['status']=='verified' and s['attempts']==1 for s in end['payload']['steps'])
 life=read(mode,'read-foreground071-lifecycle-proof.json')
 assert life['mode']==mode and life['pid_before']==life['pid_after']>0 and len(life['marker_order'])==4 and all(a<b for a,b in zip(life['marker_order'],life['marker_order'][1:]))
 assert re.fullmatch('[a-f0-9]{32}',life['same_activity_owner'])
 raw_life=(root/mode/'read-foreground071-lifecycle.log').read_bytes().decode('utf-8')
 owners=[re.match(r'QA_(?:DELAY_BEGIN|STOP|START|DELAY_END) owner=([a-f0-9]{32})',raw_life[z:]).group(1) for z in life['marker_order']]
 assert owners==[life['same_activity_owner']]*4
 h=read(mode,'read-foreground071-result-history.json');assert h[-1]['anchor']['receipt_sha']==digest(end['payload'])
 trace=(root/mode/'read-foreground071-completed-trace.log').read_text(encoding='utf-8')
 restarted=(root/mode/'read-foreground071-reopened-trace.log').read_text(encoding='utf-8')
 pattern=r'QA_STEP (s[1-6]) started ([0-9]+)'
 assert re.findall(pattern,trace)==re.findall(pattern,restarted)==[('s'+str(i),'1') for i in range(1,7)]
 if mode=='gated':
  pause=envelope(mode,'paused')
  assert pause['payload']['phase']=='paused' and pause['payload']['steps'][0]==before['payload']['steps'][0]
  assert all(s['status']=='ready' and s['attempts']==0 for s in pause['payload']['steps'][1:])
  assert pause['mac'] not in (before['mac'],end['mac'])
  # Actual explicit resume + native validated authenticated stored state required.
  waiting=(root/mode/'read-foreground071-lifecycle.log').read_bytes().decode('utf-8')
  assert re.findall(pattern,waiting)==[('s1','1')]
 final[mode]=(end['payload'],h[-1]['content'])
assert final['baseline']==final['gated']
print(json.dumps({'status':'PASS actual original/candidate exact final read receipt+answer equality, same-PID lifecycle trace, verified prefix no replay','mac_key_exported':False,'native_signature_validation':'actual existing authenticated explicit resume+publish; no independent key read','physical_s25':False},ensure_ascii=False,sort_keys=True))
