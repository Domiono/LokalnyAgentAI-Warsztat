from paired_reuse_fixture069 import FILES,MUTATION,HASH_BYTES
STEPS=[
 ('Podaj skrót kryptograficzny Logo.png, liczbę powtórzonych kluczy Ustawienia.json oraz wymiary siatki ModelA.glb.','3/3 ma odczyt'),
 ('Zapamiętaj ten sposób jako Kontrola integralności','Zapamiętałem nazwany sposób'),
 ('Podaj rozdzielczość Logo.png, liczbę powtórzonych kluczy Ustawienia.json oraz liczbę trójkątów ModelA.glb.','3/3 ma odczyt'),
 ('Zapamiętaj ten sposób jako Kontrola grafiki','Zapamiętałem nazwany sposób'),
 ('Pokaż nazwane sposoby sprawdzania','kontrola integralnosci'),
 ('Sprawdź sposobem Kontrola grafiki: Nowa.png i ModelB.glb i Inne.json','Nie mam sprawdzonego sposobu'),
 ('Sprawdź sposobem Kontrola grafiki: Nowa.png i Inne.json i ModelB.glb','Proponuję sprawdzony wcześniej sposób'),
 ('Tak, sprawdź','3/3 ma odczyt'),
 ('Wykonaj kontrolę Kontrola integralności: Nowa.png i Inne.json i ModelB.glb','Proponuję sprawdzony wcześniej sposób'),
 ('Tak, sprawdź','3/3 ma odczyt'),
 ('Zapomnij nazwany sposób Kontrola grafiki','Usunąłem nazwany sposób'),
 ('Pokaż nazwane sposoby sprawdzania','kontrola integralnosci'),
 ('Sprawdź sposobem Kontrola grafiki: Nowa.png i Inne.json i ModelB.glb','Nie mam sprawdzonego sposobu'),
]
def verify(i,a,raw,cur,proof):
 import json,hashlib
 from goal_workflow_shape068 import verified_shape
 if i==3:
  rows=json.loads(raw)['rows'];assert {r['name']:r['steps'] for r in rows}=={'kontrola integralnosci':[[0,'hash'],[1,'json'],[2,'glb']],'kontrola grafiki':[[0,'png'],[1,'json'],[2,'glbmeta']]}
  assert all(verified_shape(r) for r in rows) and 'Logo.png' not in raw and 'ModelA.glb' not in raw
  proof['raw']=raw;proof['cp']=cur
 if i in (4,5,6):assert raw==proof['raw'] and cur==proof['cp']
 if i in (6,8):assert 'Niczego jeszcze nie odczytałem' in a
 if i==7:assert 'PNG:' in a and 'GLB 2.0:' in a and 'SHA-256 (' not in a;proof['cp']=cur
 if i==8:assert cur==proof['cp'] and raw==proof['raw']
 if i==9:assert hashlib.sha256(HASH_BYTES).hexdigest() in a and 'Powtórzone klucze w tych samych obiektach JSON: 3' in a and 'GLB: potwierdzone wymiary' in a and 'PNG:' not in a;proof['cp']=cur
 if i>=10:assert [r['name'] for r in json.loads(raw)['rows']]==['kontrola integralnosci'] and cur==proof['cp']
 if i==11:assert 'kontrola grafiki' not in a
