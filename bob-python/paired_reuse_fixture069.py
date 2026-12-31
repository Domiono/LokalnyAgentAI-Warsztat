from goal_flow_fixture068 import FILES as BASE
from glb_preview_fixture060 import FILES as GOOD
FILES={'Logo.png':BASE['Obraz.png'],'Ustawienia.json':b'{"a":1,"a":2}','ModelA.glb':GOOD['model.glb'],'Nowa.png':BASE['Obraz.png'],'Inne.json':b'{"b":1,"b":2}','ModelB.glb':GOOD['model.glb']}
MUTATION=b'{"b":1,"b":2,"b":3,"b":4}';HASH_BYTES=b'synthetic-current-new-bytes'
STEPS=[
 ('Podaj skrot kryptograficzny Logo.png, liczbe powtorzonych kluczy Ustawienia.json oraz wymiary siatki ModelA.glb.','3/3 ma odczyt'),
 ('Zapamietaj ten sposob','Zapamiętałem sprawdzony sposób'),
 ('Sprawdz tak samo ModelB.glb i Inne.json i Nowa.png','Nie mam sprawdzonego sposobu'),
 ('Sprawdz tak samo Nowa.png i Inne.json i ModelB.glb','Proponuję sprawdzony wcześniej sposób'),
 ('Tak, sprawdz','3/3 ma odczyt'),
 ('Wznow plan','z czasu wcześniejszego odczytu'),
 ('Zapomnij sposob sprawdzania','Zapomniałem zapamiętane sposoby'),
 ('Sprawdz tak samo Nowa.png i Inne.json i ModelB.glb','Nie mam sprawdzonego sposobu'),
]
