from named_role_fixture069 import FILES,MUTATION,HASH_BYTES
from goal_workflow_shape068 import verified_shape
import json
STEPS=[
 ('Podaj skrót kryptograficzny Logo.png, liczbę powtórzonych kluczy Ustawienia.json oraz wymiary siatki ModelA.glb.','3/3 ma odczyt'),
 ('Zapamiętaj ten sposób jako Kontrola integralności','Zapamiętałem nazwany sposób'),
 ('Podaj rozdzielczość Logo.png, liczbę powtórzonych kluczy Ustawienia.json oraz liczbę trójkątów ModelA.glb.','3/3 ma odczyt'),
 ('Zapamiętaj ten sposób jako Kontrola grafiki','Zapamiętałem nazwany sposób'),
 ('Sprawdź sposobem Kontrola integralności: Nowa.png i Inne.json i ModelB.glb','Proponuję sprawdzony wcześniej sposób'),
 ('Tak, sprawdź','3/3 ma odczyt'),
 ('Podaj rozdzielczość Logo.png, liczbę powtórzonych kluczy Ustawienia.json oraz wymiary siatki ModelA.glb.','3/3 ma odczyt'),
 ('Zastąp nazwany sposób Kontrola integralności','Zastąpiłem nazwany sposób'),
 ('Sprawdź sposobem Kontrola integralności: Nowa.png i Inne.json i ModelB.glb','Proponuję sprawdzony wcześniej sposób'),
 ('Tak, sprawdź','3/3 ma odczyt'),
 ('Sprawdź sposobem Kontrola grafiki: Nowa.png i Inne.json i ModelB.glb','Proponuję sprawdzony wcześniej sposób'),
 ('Tak, sprawdź','3/3 ma odczyt'),
]
def verify(i,a,raw,cur,proof):
 import hashlib
 if i==3:
  rows=json.loads(raw)['rows'];proof['old']={r['name']:r for r in rows}
  assert proof['old']['kontrola integralnosci']['steps']==[[0,'hash'],[1,'json'],[2,'glb']]
 if i==5:assert 'SHA-256 (' in a and 'GLB: potwierdzone wymiary' in a and 'PNG:' not in a
 if i==7:
  rows=json.loads(raw)['rows'];now={r['name']:r for r in rows}
  assert now['kontrola integralnosci']['steps']==[[0,'png'],[1,'json'],[2,'glb']]
  assert now['kontrola grafiki']==proof['old']['kontrola grafiki'] and len(rows)==2
  assert all(verified_shape(r) for r in rows) and 'Logo.png' not in raw and 'ModelA.glb' not in raw
  proof['raw']=raw;proof['cp']=cur
 if i==8:assert raw==proof['raw'] and cur==proof['cp'] and 'Niczego jeszcze nie odczytałem' in a
 if i==9:assert 'PNG:' in a and 'GLB: potwierdzone wymiary' in a and 'SHA-256 (' not in a and 'Powtórzone klucze w tych samych obiektach JSON: 3' in a
 if i==11:assert 'PNG:' in a and 'GLB 2.0:' in a and 'SHA-256 (' not in a and raw==proof['raw']
