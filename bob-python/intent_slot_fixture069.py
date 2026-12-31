from intent_corrections_fixture066 import CSV,CSV2,JSON
FILES={'Dane.csv':CSV,'Nowe.csv':CSV2,'Config.json':JSON,'Inne.json':b'{"x":1,"x":2,"x":3}'}
CSV_TEACH=('Podsumuj kolumne Cena w pliku Dane.csv','Zapamietaj ten odczyt jako: Sprawdz obroty kwartalu')
JSON_TEACH=('Sprawdz duplikaty kluczy w pliku Config.json','Zapamietaj ten odczyt jako: Pokaz porzadek konfiguracji')
CSV_QUERIES=(
 'Chciałbym zobaczyć obroty kwartału w pliku Nowe.csv',
 'Poproszę o obroty kwartału dla pliku Nowe.csv',
 'Czy mógłbyś pokazać obroty kwartału z pliku Nowe.csv?',
 'Proszę pokaż obroty kwartału w pliku Nowe.csv',
)
JSON_QUERIES=(
 'Chciałabym zobaczyć porządek konfiguracji w pliku Inne.json',
 'Czy możesz pokazać porządek konfiguracji dla pliku Inne.json?',
 'Zweryfikuj porządek konfiguracji w pliku Inne.json',
 'Odczytaj porządek konfiguracji z pliku Inne.json',
)
MUTATED=b'Nazwa;Cena\nA;30\nB;3\n'
STEPS=[
 (CSV_TEACH[0],'Suma: 12'),
 (CSV_TEACH[1],'Zapamiętałem skrót ostatniego odczytu'),
 ('Chcialbym zobaczyc obroty kwartalu w pliku Nowe.csv','Rozpoznałem ten sam zapamiętany cel'),
 ('Tak, odczytaj','Suma: 33'),
 ('Poprosze o obroty kwartalu dla pliku Nowe.csv','Rozpoznałem ten sam zapamiętany cel'),
 ('Nie','Anulowałem zapamiętany odczyt'),
 (JSON_TEACH[0],'Powtórzone klucze w tych samych obiektach JSON: 1'),
 (JSON_TEACH[1],'Zapamiętałem skrót ostatniego odczytu'),
 ('Czy mozesz pokazac porzadek konfiguracji dla pliku Inne.json?','Rozpoznałem ten sam zapamiętany cel'),
 ('Tak, odczytaj','Powtórzone klucze w tych samych obiektach JSON: 2'),
 ('Poprosze o obroty kwartalu dla pliku Inne.json','Nie potwierdziłem tej zapamiętanej intencji'),
 ('Prosze pokaz obroty kwartalu w pliku Nowe.csv','Rozpoznałem ten sam zapamiętany cel'),
 ('Tak, odczytaj','Propozycja zapamiętanego odczytu nie jest już aktualna'),
]
def verify(i,a,raw,proof):
 import json
 if i==1:proof['raw']=raw;assert len(next(iter(json.loads(raw).values())))==1
 if i in (2,4,8,11):assert 'Nie odczytałem jeszcze treści' in a and 'Suma:' not in a and 'Powtórzone klucze w tych samych' not in a
 if i in (2,3,4,5,6):assert raw==proof['raw']
 if i==7:proof['raw']=raw;assert len(next(iter(json.loads(raw).values())))==2
 if i>=8:assert raw==proof['raw']
