"""Independent actual native result and exact scope receipts, no reliance on public claims."""
import json,sys,xml.etree.ElementTree as ET
from pathlib import Path
from audit_glb import audit
from host_stream075 import check_phase
p=Path(sys.argv[1]);q=Path(__file__).parent;fixture=json.loads((q/'locked-native-fixture.json').read_text());raw=(p/'lateral-saved.glb').read_bytes();actual=audit(raw,fixture,True);assert actual==json.loads((p/'lateral-glb-audit.json').read_text());expected=json.loads((q/'host-reference-expected.json').read_text());assert all(v['mesh_sha_1um']==expected['parts'][k]['mesh_sha_1um'] for k,v in actual['parts'].items())
m=json.loads((p/'lateral-host-stream.json').read_text());assert not m['fatal_exception'] and not m['error'];labels=['default_off_and_cancel','typed_gap_hold_then_repair','explicit_initial_preview','explicit_material_pivot_revision','explicit_changed_only_preview_save','restart_disable_preserve_exact_export'];assert [z['label'] for z in m['phases']]==labels and [z['verified'] for z in m['phases']]==[0,0,3,0,1,0] and all(z['held']==0 for z in m['phases']);hosts=[r['seq'] for r in m['records'] if r['tag']=='BobGeometry070'];assert hosts==[seq for z in m['phases'] for seq in z['host_seqs']]
for z in m['phases']:assert check_phase(m['records'],z['start'],z['end'],z['verified'],z['held'])=={k:v for k,v in z.items() if k!='label'}
def tree(n):return [z for z in ET.parse(p/('lateral-'+n+'.xml')).getroot().iter('node') if z.get('package')=='pl.localagent.ai.bob']
def txt(n):return '\n'.join(z.get('text','') for z in tree(n))
for n in ('default-off','disabled'):assert 'Włączyć lokalny warsztat 3D?' in txt(n)
assert 'Nie potwierdziłem zestawu.' in txt('gap-held') and 'Niczego nie uruchomiono.' in txt('gap-held')
for n in ('reviewed','revision-reviewed'):
 t=txt(n);assert 'Uruchomić lokalny zestaw części?' in t and 'Styk boczny (X)' in t and 'Styk boczny (Y)' in t and 'Bez internetu i zapisu w projekcie.' in t
for n in ('initial-preview','revised-preview'):assert any(z.get('class')=='android.widget.ImageView' and z.get('content-desc')=='Zweryfikowana geometria modelu 3D' for z in tree(n))
assert 'Zapisano GLB i sprawdzono dokładne bajty.' in txt('saved')
assert not (p/'crash.log').read_bytes()
result={'actual_glb':actual,'actual_host_phases':[{k:z[k] for k in ('label','verified','held','receipt_count','cleanup_count')} for z in m['phases']],'host_records':len(hosts),'exact_host_world_mesh_parity':True,'explicit_saf':True,'restart_disable_export_unchanged':True,'scope':'API35 x86_64 emulator actual manual typed candidate; no physical phone/model language/structural strength claim'};(p/'verified-native.json').write_text(json.dumps(result,indent=2,sort_keys=True));print('PASS independent lateral077 actual native receipts, geometry/volume/pivot/material/contact and exact export')
