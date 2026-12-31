from intent_slot_fixture069 import CSV_TEACH,JSON_TEACH,FILES as BASE
FILES={**BASE,'Trzecie.csv':b'Nazwa;Cena\nA;44\n','Prywatne.csv':b'Nazwa;Cena\nA;999\n'}
CSV_Q='Chcialbym zobaczyc obroty kwartalu w nowym pliku tego projektu'
JSON_Q='Poprosze o porzadek konfiguracji dla innego pliku z biezacego projektu'
CHANGED=b'Nazwa;Cena\nA;55\n'
STEPS=[
 (CSV_TEACH[0],'Suma: 12'),
 (CSV_TEACH[1],'Zapamiętałem skrót ostatniego odczytu'),
 (CSV_Q,'Znalazłem inne pliki tego samego typu (2)'),
 ('Tak, odczytaj','Wybierz dokładnie jeden numer'),
 ('Odczytaj plik 2','Suma: 55'),
 (JSON_TEACH[0],'Powtórzone klucze w tych samych obiektach JSON: 1'),
 (JSON_TEACH[1],'Zapamiętałem skrót ostatniego odczytu'),
 (JSON_Q,'Znalazłem jeden inny plik'),
 ('Tak, odczytaj','Powtórzone klucze w tych samych obiektach JSON: 2'),
 (CSV_Q,'Znalazłem inne pliki tego samego typu (2)'),
 ('Odczytaj plik 1','Lista plików lub zapamiętane znaczenie zmieniły się'),
]
def verify(i,a,raw,proof):
 import json
 if i==1:proof['csv']=raw
 if i in (2,3,4,5):assert raw==proof['csv']
 if i in (2,9):
  assert 'Nowe.csv' in a and 'Trzecie.csv' in a and 'Prywatne.csv' not in a and 'Dane.csv' not in a and 'Suma:' not in a and 'Nie odczytałem jeszcze treści' in a
 if i==4:assert 'wybranego pliku Trzecie.csv' in a and 'Suma: 55' in a
 if i==7:assert 'Inne.json' in a and 'Config.json' not in a and 'Nie odczytałem jeszcze treści' in a
 if i==6:proof['both']=raw;assert len(next(iter(json.loads(raw).values())))==2
 if i>=7:assert raw==proof['both']
