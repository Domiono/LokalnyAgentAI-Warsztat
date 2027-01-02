"""Independent native evidence verification; synthetic only, no inference claim."""
import json,re,hashlib,struct,sys
from pathlib import Path
p=Path(sys.argv[1])/'gated'
def obj(n):return json.loads((p/n).read_text(encoding='utf-8'))
def log(n):return (p/n).read_text(encoding='utf-8')
old=b'GGUF-old-synthetic-bytes-never-replaced'
good=b'GGUF'+struct.pack('<IQQ',3,1,0)+b'\0'*(128-24)
big=b'GGUF'+struct.pack('<IQQ',3,1,0)+b'\0'*(2*1024*1024-24)
before=obj('import072-before.json');selected=obj('import072-selected.json');c=obj('import072-child-proof.json');copy=obj('import072-crash-copy.json');stage=obj('import072-crash-stage.json')
assert before['history']==[] and before['registry']==[]
name=selected['selected'];assert re.fullmatch(r'imported-[a-f0-9]{32}\.gguf',name) and selected['registry']==[name+':128:'+hashlib.sha256(good).hexdigest()] and selected['history']==[]
assert c['old_child']==c['after_invalid']==c['after_copy_cancel'] and re.fullmatch(r'[0-9]+',c['old_child']) and c['after_health_failure'] is None and c['old_bytes_retained'] is True
assert copy['selected']==selected and copy['no_child'] is True and copy['old_sha']==hashlib.sha256(old).hexdigest()
assert name in copy['candidate_names'] and len(copy['candidate_names'])==2 and sum(n.startswith('.import-') for n in copy['candidate_names'])==1
assert 0<copy['partial_bytes']<len(big) and copy['partial_sha']==hashlib.sha256(big[:copy['partial_bytes']]).hexdigest()
assert stage['selected']==before and stage['no_child'] is True and stage['old_sha']==hashlib.sha256(old).hexdigest() and stage['staged_bytes']==128 and stage['staged_sha']==hashlib.sha256(good).hexdigest()
assert len(stage['candidate_names'])==1 and re.fullmatch(r'imported-[a-f0-9]{32}\.gguf',stage['candidate_names'][0])
first=log('import072-first-trace.log');second=log('import072-copy-crash-trace.log');last=log('import072-last-trace.log')
assert first.count('QA_SPAWN alive=true')==3 and first.count('QA_IMPORT_FINISHED selected=false')==3 and first.count('QA_IMPORT_FINISHED selected=true')==1 and 'QA_IDLE_RELEASE engine=null' in first
assert second.count('QA_SPAWN alive=true')==1 and 'QA_COPY_FIRST' in second and 'QA_IDLE_RELEASE engine=null' in second
assert 'QA_STAGED' in last and 'QA_SPAWN' not in last
assert all('QA_UNEXPECTED_TRANSPORT' not in t for t in (first,second,last))
assert obj('import072-last-state.json')==before
print(json.dumps({'status':'PASS_EXACT_NATIVE_IMPORT_PROOF','previous_owner_preserved_invalid_cancel':True,'health_failure_rollback':True,'healthy_atomic_registry_restart':True,'actual_copy_and_staged_crash_old_pointer':True,'orphans_held_no_auto_activation':True,'no_weights_inference_or_physical_claim':True},sort_keys=True))
