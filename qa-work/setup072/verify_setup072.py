"""Independent exact synthetic lifecycle proof, no model weights or actual memory claim."""
import json,re,sys
from pathlib import Path
p=Path(sys.argv[1])/'gated'
def obj(n):return json.loads((p/n).read_text(encoding='utf-8'))
r=obj('setup072-process-proof.json');i=obj('setup072-idle-proof.json');o=obj('setup072-background-owner.json')
t=(p/'setup072-trace.log').read_text(encoding='utf-8')
assert r['spawns']==5 and r['stopped']==3 and r['inference_requests']==0 and r['selected_and_history_unchanged'] is True
assert i['pid']==r['activity_pid']==o['pid_before']==o['pid_after'] and i['child_absent'] is True and i['spawns']==5 and i['idle_released'] is True
assert i['snapshot']==i['initial_snapshot']==obj('setup072-state.json') and i['snapshot']['history']==[]
assert t.count('QA_SPAWN alive=true')==5 and t.count('QA_STOPPED engine=null')==3 and t.count('QA_READY owner=')==2 and t.count('QA_IDLE_RELEASE engine=null')==1 and 'QA_UNEXPECTED_TRANSPORT' not in t
assert [x for x in re.findall(r'QA_SPAWN alive=true model=(\S+)',t)]==['model.gguf','model.gguf','bielik-15b-chat.gguf','model.gguf','model.gguf']
keys=['QA_HOME','QA_TRIM level=80 hidden=true','QA_STOPPED engine=null','QA_START'];pos=[];owners=[]
for key in keys:
 j=t.index(key,pos[-1]+1 if pos else 0);pos.append(j);owners.append(re.search(r'owner=([a-f0-9]{32})',t[j:].splitlines()[0]).group(1))
assert pos==o['marker_order'] and len(set(owners))==1 and owners[0]==o['owner'] and o['trim_level']==80
assert all(re.fullmatch(r'[0-9]+',r[k]) for k in ('explicit_cancel_child','first_ready_child','selection_cancel_child','background_cancel_child','fresh_ready_child'))
print(json.dumps({'status':'PASS_EXACT_SETUP_NATIVE_PROOF','explicit_cancel':True,'installed_selection_rollback':True,'actual_hidden_trim_callback':True,'same_pid_activity':True,'normal_child_cleanup_and_idle_release':True,'no_auto_restart_or_inference':True,'physical_memory_not_measured':True},sort_keys=True))
