import json
from file_selection_fixture067 import FILES
STEPS=[
 ("Znajdz plik settings.json","Znalezione dokładne nazwy pliku: 2"),
 ("Wybierz drugi plik","Wybrano plik nr 2: b/settings.json"),
 ("Zapamietaj ten wybor pliku","Zapamiętałem ten wybór"),
 ("Znajdz plik settings.json","Zapamiętany wybór dla tej samej listy: nr 2"),
 ("Wybierz zapamietany plik","Wybrano plik nr 2: b/settings.json"),
 ("Zdiagnozuj znaleziony plik","Powtórzone klucze"),
 ("Znajdz plik settings.json","Znalezione dokładne nazwy pliku: 3"),
 ("Wybierz zapamietany plik","Lista nazw lub projekt się zmieniły"),
 ("Znajdz plik settings.json","Znalezione dokładne nazwy pliku: 3"),
 ("Wybierz pierwszy plik","Wybrano plik nr 1: a/settings.json"),
 ("Zmien zapamietany wybor pliku","Zapamiętałem ten wybór"),
 ("Znajdz plik settings.json","Zapamiętany wybór dla tej samej listy: nr 1"),
 ("Wybierz zapamietany plik","Wybrano plik nr 1: a/settings.json"),
 ("Usun zapamietany wybor pliku settings.json","Usunąłem zapamiętany wybór"),
 ("Znajdz plik settings.json","Znalezione dokładne nazwy pliku: 3"),
]
def verify(i,a,raw,proof):
 data=json.loads(raw or '{}')
 assert 'settings.json' not in (raw or '') and 'b/' not in (raw or '')
 if i==2:assert list(data.values())[0][1]==2;proof['raw']=raw
 if i in (3,4,5,6,7,8,9):assert raw==proof['raw']
 if i in (6,8,14):assert 'Zapamiętany wybór' not in a
 if i>=10 and i<13:assert list(data.values())[0][1]==1
 if i>=13:assert data=={}
