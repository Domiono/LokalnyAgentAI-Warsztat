"""Independent native evidence verification; actual synthetic owned processes, no inference."""
import hashlib,json,re,sys,xml.etree.ElementTree as ET
from pathlib import Path
p=Path(sys.argv[1])/'gated'
obj=lambda n:json.loads((p/(n+'.json')).read_text())
text=lambda n:(p/n).read_text()
names=['initial074','pending074','stopped074','unconfirmed074','reclaimed074','stale074','fresh074','finished074']
initial,pending,stopped,held,reclaimed,stale,fresh,finished=rows=[obj(n) for n in names]
oldsha=hashlib.sha256(b'GGUF-old-synthetic-bytes-never-replaced').hexdigest()
selection=initial['selection'];assert selection['selected'] is None and selection['registry']==[] and selection['history_rows']>=2 and re.fullmatch('[a-f0-9]{64}',selection['history_sha'])
pid=initial['pid'];f=initial['foreign'];e1=initial['engine'];e2=held['engine'];e3=reclaimed['engine'];e4=fresh['engine']
assert len({pid,f,e1,e2,e3,e4})==6 and all(re.fullmatch('[0-9]+',x) for x in (pid,f,e1,e2,e3,e4))
assert all(x['pid']==pid and x['selection']==selection and x['old_sha']==oldsha for x in rows)
assert [set(x['children']) for x in rows]==[{e1,f},{e1,f},{f},{e2,f},{e3,f},{f},{e4,f},set()]
assert [x['spawns'] for x in rows]==[1,1,1,2,3,3,4,4]
assert pending['busy_start_held'] and stale['home_return'] and finished['foreign_reaped']
assert reclaimed['old_engine']==e2 and stale['old_engine']==e3
assert obj('stop074-last-state')==selection
assert obj('project-scope074')=={'authority':'com.android.externalstorage.documents','document_id':'primary:Documents/BobQA','project_label':'Projekt: BobQA'}
protected=obj('protected-before')
assert protected==obj('protected-after') and protected['history_rows']==selection['history_rows'] and protected['method_count']==1 and len(protected['source_sha'])==6
assert re.fullmatch('[a-f0-9]{64}',protected['state_sha']) and all(re.fullmatch('[a-f0-9]{64}',v) for v in protected['source_sha'].values())
trace=text('stop074-last-trace.log')
assert 'QA_UNEXPECTED_TRANSPORT' not in trace
assert trace.count('QA_SPAWN alive=true selected=model.gguf')==4 and trace.count('QA_HEALTH_OK')==4
assert trace.count('QA_STOP_ENTER exact=true worker=true foreign=true')==6
assert trace.count('QA_STOP_END alive=false engine=null foreign=true')==4
assert trace.count('QA_STOP_UNCONFIRMED alive=true')==2
assert trace.count('QA_STOP_GATE alive=true')==trace.count('QA_STOP_RELEASE alive=true')==2
assert trace.count('QA_FOREIGN_START alive=true')==trace.count('QA_FOREIGN_END alive=false')==1
stopend=[m.start() for m in re.finditer('QA_STOP_END alive=false engine=null foreign=true',trace)]
spawn=[m.start() for m in re.finditer('QA_SPAWN alive=true selected=model.gguf',trace)]
gates=[m.start() for m in re.finditer('QA_STOP_GATE alive=true',trace)]
releases=[m.start() for m in re.finditer('QA_STOP_RELEASE alive=true',trace)]
assert spawn[0]<gates[0]<releases[0]<stopend[0]<spawn[1]<stopend[1]<spawn[2]<gates[1]<releases[1]<stopend[2]<spawn[3]<stopend[3]
assert 'QA_ONSTOP epoch=' in trace[gates[1]:releases[1]]
assert 'QA_RAM alive=false controlled=5368709120' in trace[stopend[1]:spawn[2]]
assert 'QA_RAM alive=true' not in trace[stopend[1]:spawn[2]]
stopped_label='Silnik zatrzymany. Model zwolniony z RAM-u; wybrany plik zachowany.'
for file,label in [('stop-pending074.xml','Zatrzymuję lokalny model…'),('stop-confirmed074.xml',stopped_label),('stop-unconfirmed074.xml','Nie potwierdziłem zwolnienia procesu modelu. Wybrany model pozostaje bez zmian; nie uruchamiam drugiego.'),('stale-held074.xml','Wybierz model ponownie. Nie uruchomiłem nowego modelu.')]:
 r=ET.fromstring(text(file));assert any(n.get('package')=='pl.localagent.ai.bob' and n.get('text')==label for n in r.iter('node')),(file,label)
 if file=='stop-pending074.xml':assert all(n.get('text')!=stopped_label for n in r.iter('node'))
print(json.dumps({'status':'PASS_EXACT_NATIVE_EXPLICIT_STOP_PROOF','same_pid':True,'actual_owned_worker_wait_and_truthful_status':True,'foreign_child_unchanged_until_own_reap':True,'busy_start_held':True,'actual_unconfirmed_child_and_fresh_reclaim':True,'post_reap_controlled_ram_gate':True,'same_pid_home_stale_hold_and_explicit_new_start':True,'protected_receipt_method_and_old_bytes_unchanged':True,'no_actual_inference_physical_s25_or_real_ram_telemetry':True},sort_keys=True))
