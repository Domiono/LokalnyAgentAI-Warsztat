"""Independent final proof checks for actual synthetic compact Workshop UI; no APK or public content."""
import hashlib,json,sys,xml.etree.ElementTree as ET
from pathlib import Path
from host_stream075 import check_phase
p=Path(sys.argv[1]);sha=lambda b:hashlib.sha256(b).hexdigest();g='Zrob model 3D dwuczesciowej platformy z otworem'
raw=(p/'spatial-workshop-saved.glb').read_bytes();assert len(raw)==2384 and sha(raw)=='b543d8390d584cc49eb3a893f63dc3f8e207c20b357f806e6e850747717c6803'
assert json.loads((p/'geometry-export-proof.json').read_text())=={'sha256':sha(raw),'length':len(raw),'explicit_saf':True}
m=json.loads((p/'spatial-workshop-host-stream.json').read_text());assert not m['fatal_exception'] and not m['error'];assert [z['verified'] for z in m['phases']]==[0,0,0,2,0,0]
assert [z['label'] for z in m['phases']]==['default_off_and_cancel_form','visible_choice_continue_and_context','explicit_compact_form_and_review','explicit_run_and_save','visible_choice_discard_and_retired_context','restart_no_replay_and_disable']
allhosts=[r['seq'] for r in m['records'] if r['tag']=='BobGeometry070'];assert allhosts==[seq for z in m['phases'] for seq in z['host_seqs']]
for z in m['phases']:assert check_phase(m['records'],z['start'],z['end'],z['verified'],z['held'])=={k:v for k,v in z.items() if k!='label'}
def tree(n):return [z for z in ET.parse(p/n).getroot().iter('node') if z.get('package')=='pl.localagent.ai.bob']
def txt(n):return '\n'.join(z.get('text','') for z in tree(n))
for n in ('spatial-workshop-default-off.xml','spatial-workshop-disabled.xml'):
 t=txt(n);assert 'Włączyć lokalny warsztat 3D?' in t and 'NIE' in t and 'WŁĄCZ' in t
assert 'Wybrano dalszy ciąg' in txt('spatial-workshop-choice-continued.xml') and 'Cel z rozmowy: „'+g+'”' in txt('spatial-workshop-bound-goal.xml')
assert 'Zakończono niezrealizowany cel' in txt('spatial-workshop-choice-retired.xml') and 'Zestaw prostych części z ręcznie wybranych wymiarów.' in txt('spatial-workshop-retired-goal.xml') and 'Cel z rozmowy:' not in txt('spatial-workshop-retired-goal.xml')
t=txt('spatial-workshop-typed.xml');assert all(s in t for s in ('30 × 20 × 4 cm','18 × 12 × 4 cm','65.0, 70.0','otwór 4 × 4 cm; środek X/Y [2.0, 0.0]','czesc1 → czesc2'))
t=txt('spatial-workshop-reviewed.xml');assert all(s in t for s in ('Uruchomić lokalny zestaw części?','URUCHOM LOKALNIE','ANULUJ','liczba otworów przelotowych 1','wolny przelot','Bez internetu i zapisu w projekcie.'))
assert any(z.get('class')=='android.widget.ImageView' and z.get('content-desc')=='Zweryfikowana geometria modelu 3D' for z in tree('spatial-workshop-preview.xml'))
assert 'Zapisano GLB i sprawdzono dokładne bajty.' in txt('spatial-workshop-saved.xml') and not (p/'crash.log').read_bytes()
result={'sha256':sha(raw),'bytes':len(raw),'actual_compact_assembly':'offset_top','actual_phases':[{'label':z['label'],'verified':z['verified'],'held':z['held'],'receipt_count':z['receipt_count'],'cleanup_count':z['cleanup_count']} for z in m['phases']],'actual_host_records':len(allhosts),'actual_choice_carry_retire':True,'exact_save':True,'scope':'production Android API35 emulator manual form only, no Windows or model claim'}
(p/'spatialworkshop075-verified.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
print('PASS final scoped independent Workshop receipt/visible choice/manual form/GLB evidence')
