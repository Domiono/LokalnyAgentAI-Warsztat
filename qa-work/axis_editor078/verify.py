"""Independent actual native result and exact scope receipts, no reliance on public claims."""
import json,sys,xml.etree.ElementTree as ET
from pathlib import Path
from audit_glb import audit
from host_stream075 import check_phase
p=Path(sys.argv[1]);q=Path(__file__).parent;fixture=json.loads((q/'locked-native-fixture.json').read_text());raw=(p/'axis-saved.glb').read_bytes();actual=audit(raw,fixture,True);assert actual==json.loads((p/'axis-glb-audit.json').read_text());expected=json.loads((q/'host-reference-expected.json').read_text())['y_after'];assert actual==expected
m=json.loads((p/'axis-host-stream.json').read_text());assert not m['fatal_exception'] and not m['error'];labels=['default_off_and_cancel','typed_axis_change_contact_hold','explicit_initial_preview','explicit_material_pivot_revision','explicit_changed_only_preview_save','restart_disable_preserve_exact_export'];assert [z['label'] for z in m['phases']]==labels and [z['verified'] for z in m['phases']]==[0,0,3,0,1,0] and all(z['held']==0 for z in m['phases']);hosts=[r['seq'] for r in m['records'] if r['tag']=='BobGeometry070'];assert hosts==[seq for z in m['phases'] for seq in z['host_seqs']]
for z in m['phases']:assert check_phase(m['records'],z['start'],z['end'],z['verified'],z['held'])=={k:v for k,v in z.items() if k!='label'}
def tree(n):return [z for z in ET.parse(p/('axis-'+n+'.xml')).getroot().iter('node') if z.get('package')=='pl.localagent.ai.bob']
def txt(n):return '\n'.join(z.get('text','') for z in tree(n))
for n in ('default-off','disabled'):assert 'Włączyć lokalny warsztat 3D?' in txt(n)
assert 'Nie potwierdziłem zestawu.' in txt('gap-held') and 'Niczego nie uruchomiono.' in txt('gap-held')
for n in ('reviewed','revision-reviewed'):
 t=txt(n);assert 'Uruchomić lokalny zestaw części?' in t and 'Oś walca bazowego Y' in t and 'Wzdłuż Y' in t and 'Pionowo w dół' in t and 'Bez internetu i zapisu w projekcie.' in t
for axis in ('X','Y'):
 nodes=tree(axis.lower()+'-blank')
 for title in ['Średnica poprzeczna walca (cm)','Długość walca wzdłuż '+axis+' (cm)']:
  hit=[z for z in nodes if z.get('class')=='android.widget.EditText' and z.get('content-desc')==title];assert len(hit)==1 and hit[0].get('text')==''
for n in ('y-hole-locked','y-reopened'):
 nodes=tree(n);hit=[z for z in nodes if z.get('class')=='android.widget.Spinner' and z.get('content-desc')=='Kierunek otworu'];assert len(hit)==1 and hit[0].get('enabled')=='false' and 'Y (bokiem)' in txt(n)
nodes=tree('y-reopened')
for title,value in zip(['Średnica / wymiar otworu X (cm)','Wymiar prostokątnego otworu Z (cm)','Środek otworu X względem części (cm)','Środek otworu Z względem części (cm)'],['4','6','-3','-1']):
 hit=[z for z in nodes if z.get('class')=='android.widget.EditText' and z.get('content-desc')==title];assert len(hit)==1 and hit[0].get('text')==value
assert 'support → upright (styk poziomy)' in txt('contact-retained') and 'round_y → support (styk boczny Y)' not in txt('contact-retained')
for n in ('initial-preview','revised-preview'):assert any(z.get('class')=='android.widget.ImageView' and z.get('content-desc')=='Zweryfikowana geometria modelu 3D' for z in tree(n))
picker=[z for z in ET.parse(p/'axis-picker.xml').getroot().iter('node') if z.get('package')=='com.google.android.documentsui']
assert len([z for z in picker if z.get('class')=='android.widget.EditText' and z.get('text')=='Bob-axial079-test.glb'])==1
assert len([z for z in picker if z.get('class')=='android.widget.Button' and z.get('text','').upper() in ('SAVE','ZAPISZ') and z.get('enabled')=='true'])==1
assert 'Zapisano GLB i sprawdzono dokładne bajty.' in txt('saved') and 'Zapisz GLB…' not in txt('saved') and not any(z.get('content-desc')=='Zweryfikowana geometria modelu 3D' for z in tree('saved'))
assert not (p/'crash.log').read_bytes()
result={'actual_glb':actual,'actual_host_phases':[{k:z[k] for k in ('label','verified','held','receipt_count','cleanup_count')} for z in m['phases']],'host_records':len(hosts),'exact_host_world_mesh_parity':True,'explicit_saf':True,'restart_disable_export_unchanged':True,'scope':'API35 x86_64 emulator actual manual typed candidate; no physical phone/model language/structural strength claim'};(p/'verified-native.json').write_text(json.dumps(result,indent=2,sort_keys=True));print('PASS independent axial079 actual native receipts, geometry/volume/pivot/material/contact and exact export')
