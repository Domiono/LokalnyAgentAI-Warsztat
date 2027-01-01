"""Exact bounded synthetic evidence; no model, no physical S25."""
import pathlib,sys,json,hashlib,struct,re,xml.etree.ElementTree as ET
p=pathlib.Path(sys.argv[1])/'gated'
def obj(n):return json.loads((p/n).read_text())
def text(n):return (p/n).read_text()
def sha(b):return hashlib.sha256(b).hexdigest()
good=b'GGUF'+struct.pack('<IQQ',3,1,0)+bytes(128-24)
big=b'GGUF'+struct.pack('<IQQ',3,1,0)+bytes(8*1024*1024-24)
before=obj('import072-before.json');selected=obj('import072-selected.json');c=obj('import072-child-proof.json')
assert before['history']==[] and before['registry']==[]
name=selected['selected'];assert selected['registry']==[name+':128:'+sha(good)] and selected['history']==[]
assert c['old_child']==c['after_invalid']==c['after_copy_cancel'] and c['after_health_failure'] is None and c['old_bytes_retained']
for f,field,size,data in [('import073-copy-recovery.json','partial',len(big),big),('import073-staged-recovery.json','staged',128,good)]:
 d=obj(f);assert d['prior']==d['after']==selected and d[field+'_bytes']==size and d[field+'_sha']==sha(data)
 assert d['journal_removed'] and d['only_registered_remains'] and re.fullmatch('[a-f0-9]{64}',d['journal_sha'])
q=obj('import073-previous-usable.json');assert q['prior']==q['after']==selected and q['idle_reaped'] and re.fullmatch('[0-9]+',q['child'])
n=obj('import073-new-after-recovery.json');assert n['prior']==selected and n['previous_custom_preserved'] and n['journal_removed'] and n['after']['selected']!=name and len(n['after']['registry'])==2 and selected['registry'][0] in n['after']['registry']
x=obj('import073-legacy-held.json');assert x['legacy']=='.import-'+'a'*32+'.part' and x['unchanged'] and x['journal_absent']
x=obj('import073-activation-held.json');assert x['old_pointer_preserved'] and x['no_child'] and re.fullmatch('imported-[a-f0-9]{32}[.]gguf',x['candidate']) and re.fullmatch('[a-f0-9]{64}',x['journal_sha'])
for n,needle in [('import073-copy-recovered.xml','Potwierdzony niedokończony import zamknięty.'),('import073-legacy-held.xml','Zachowano niedokończony import.'),('import073-activation-held.xml','Brak potwierdzonego zarejestrowanego modelu')]:
 assert any(needle in x.get('text','') for x in ET.parse(p/n).iter('node')),n
for n,needle in [('import073-copy-trace.log','QA_COMMITTED_CHECKPOINT'),('import073-staged-trace.log','QA_STAGED'),('import073-complete-trace.log','QA_IMPORT_FINISHED selected=true'),('import072-last-trace.log','QA_ACTIVATION_POSSIBLE')]:
 s=text(n);assert needle in s and 'QA_UNEXPECTED_TRANSPORT' not in s,n
print(json.dumps({'status':'PASS_EXACT_NATIVE_IMPORT_ORPHAN073','copy_and_stage_signed_exact_discard':True,'previous_registered_explicit_start_after_recovery':True,'new_import_after_explicit_recovery':True,'legacy_and_activation_uncertainty_held':True,'normal_invalid_cancel_health_and_commit':True,'no_weights_inference_or_physical_claim':True},sort_keys=True))
