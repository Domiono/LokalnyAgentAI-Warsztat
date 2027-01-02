"""Independent exact proof for actual disposable UI; no inference/physical claim."""
import json,re,hashlib,struct,sys,xml.etree.ElementTree as ET
from pathlib import Path
p=Path(sys.argv[1])/'gated'
def obj(n):return json.loads((p/n).read_text(encoding='utf-8'))
def log(n):return (p/n).read_text(encoding='utf-8')
old=b'GGUF-old-synthetic-bytes-never-replaced'
good=b'GGUF'+struct.pack('<IQQ',3,1,0)+b'\0'*(128-24)
sha=hashlib.sha256(old).hexdigest()
before=obj('import072-before.json');selected=obj('import072-selected.json');c=obj('import072-child-proof.json')
race=obj('race074.json');restored=obj('restored-old074.json')
assert before['history_rows']>=2 and before['registry']==[]
name=selected['selected'];assert re.fullmatch(r'imported-[a-f0-9]{32}\.gguf',name)
assert selected['registry']==[name+':128:'+hashlib.sha256(good).hexdigest()]
assert (selected['history_sha'],selected['history_rows'])==(before['history_sha'],before['history_rows'])
assert c['old_child']==c['after_invalid']==c['after_copy_cancel'] and re.fullmatch(r'[0-9]+',c['old_child'])
assert c['after_health_failure'] is None and c['old_bytes_retained'] is True
assert restored['selection']==before and restored['old_sha']==sha==race['old_sha'] and restored['pid']==race['same_pid']
assert re.fullmatch(r'[0-9]+',race['same_pid']) and re.fullmatch(r'[0-9]+',restored['child']) and restored['child']!=c['old_child']
label='Model: Qwen Coder 3B (tylko badania/testy) · zapisany · Zmień'
assert race['current_label']==label
xml=ET.fromstring(log('import072-health-held.xml'))
assert any(n.get('text')==label for n in xml.iter('node'))
assert obj('project-scope074.json')=={'authority':'com.android.externalstorage.documents','document_id':'primary:Documents/BobQA','project_label':'Projekt: BobQA'}
protected=obj('protected-before.json')
assert protected==obj('protected-after.json') and protected['history_rows']==before['history_rows'] and protected['method_count']==1
assert re.fullmatch('[a-f0-9]{64}',protected['state_sha']) and len(protected['source_sha'])==6
assert all(re.fullmatch('[a-f0-9]{64}',v) for v in protected['source_sha'].values())
first=log('import072-first-trace.log');last=log('import072-last-trace.log')
read=re.findall(r'QA_LABEL_READ (imported-[a-f0-9]{32}\.gguf)',first);assert len(read)==1
candidate=read[0]
markers=['QA_LABEL_READ '+candidate,'QA_LABEL_ROLLBACK current=model.gguf selected=false','QA_LABEL_RESUMED current=model.gguf captured='+candidate,'QA_LABEL_RENDER Model: Importowany GGUF '+candidate[9:17]+' · niepobrany · Zmień','QA_LABEL_RENDER '+label]
pos=-1
for m in markers:
 pos=first.find(m,pos+1);assert pos>=0,m
assert first.count('QA_SPAWN alive=true')==4 and first.count('QA_IMPORT_FINISHED selected=false')==3 and first.count('QA_IMPORT_FINISHED selected=true')==1 and 'QA_IDLE_RELEASE engine=null' in first
assert last.count('QA_SPAWN alive=true')==1 and 'QA_IDLE_RELEASE engine=null' in last
assert all('QA_UNEXPECTED_TRANSPORT' not in t for t in (first,last))
assert obj('import072-last-state.json')==selected
print(json.dumps({'status':'PASS_EXACT_NATIVE_LABEL_ROLLBACK_PROOF','actual_ui_read_worker_rollback_overlap':True,'coherent_captured_then_restored_label':True,'old_child_invalid_cancel_preserved':True,'old_selection_and_explicit_restart':True,'registered_valid_restart':True,'native_keystore_receipt_and_method_reopened_unchanged':True,'no_weights_inference_or_physical_claim':True},sort_keys=True))
