"""Deterministic, editable command examples; never launches an action."""
import re
from natural_chat import fold
import catalog_search059
CATS={'internet':'Internet','github':'GitHub','grafika':'Grafika i modele 3D','pliki':'Pliki i projekt','codzienne':'Codzienne sprawy'}
EXAMPLES={
 'internet':[('Szukaj w Wikipedii','Wyszukaj w Wikipedii Godot'),('Odczytaj kanał wiadomości','Przeczytaj RSS https://www.w3.org/news/feed/'),('Zmień źródło poprzedniego wyszukiwania','A w Crossref?')],
 'github':[('Wyświetl katalog repozytorium','Pokaż pliki repozytorium godotengine/godot'),('Odczytaj fragment kodu','Pokaż kod z repozytorium godotengine/godot plik core/math/vector2.h wiersze 1-4'),('Odczytaj następne wiersze','Pokaż kolejne wiersze')],
 'grafika':[('Atlas czterech tekstur','Zrób atlas tekstur a.png b.png c.png d.png jako atlas.png'),('Mapa normalna z wysokości','Utwórz mapę normalną z mapy wysokości height.png jako normal.png siła 3'),('Pamięć tekstur modelu GLB','Sprawdź pamięć tekstur GLB w pliku model.glb'),('Czasy animacji modelu GLB','Sprawdź czasy animacji GLB w pliku model.glb'),('Skala i obroty węzłów GLB','Sprawdź transformacje węzłów GLB w pliku model.glb')],
 'pliki':[('Porównaj archiwa','Porównaj archiwa old.zip i new.zip'),('Konwertuj CSV do JSON','Zamień CSV list.csv na output.json'),('Dokument z Markdown do druku','Zamień Markdown notes.md na output.html'),('Sprawdź cykle scen Godot','Sprawdź cykle scen Godot'),('Normalizuj szczyt WAV','Normalizuj WAV voice.wav do output.wav na -3 dBFS')],
 'codzienne':[('Przelicz jednostki','Przelicz 200 bar na MPa'),('Różnica dat','Ile dni od 2026-12-30 do 2027-01-15?'),('Dodaj zadanie do lokalnej listy','Dodaj zadanie do listy: sprawdź projekt'),('Pokaż lokalną listę zadań','Pokaż listę zadań')]}
NEW_EXAMPLES={}
NEW_EXAMPLES['internet'] = [('Przeszukaj internet po polsku', 'Czy możesz przeszukać internet na temat Godot?')]
NEW_EXAMPLES['github'] = [('Przeczytaj publiczne zgłoszenie i komentarze', 'Przeczytaj zgłoszenie 125644 w repozytorium godotengine/godot'), ('Wybierz zgłoszenie z wyników', 'Przeczytaj zgłoszenie 1')]
NEW_EXAMPLES['grafika'] = [('Stwórz krzesło 3D', 'Możesz wygenerować model 3D krzesła?'), ('Zbuduj własną bryłę', 'Zbuduj szkic 3D z bryły box podstawa 18x18x2 cm'), ('Dołącz część do szkicu', 'Dodaj do szkicu 3D walec slupek 3x3x25 cm na części podstawa'), ('Wytłocz sylwetkę PNG', 'Wytłocz sylwetkę z pliku znak.png szerokość 60 cm grubość 3 cm'), ('Pokaż geometrię GLB', 'Pokaż podgląd GLB z pliku model.glb'), ('Pokaż rzeczywiste tekstury GLB', 'Pokaż kolorowy podgląd GLB z pliku model.glb'), ('Zmierz całą scenę GLB', 'Sprawdź wymiary całej sceny GLB w pliku model.glb')]
NEW_EXAMPLES['pliki'] = [('Sprawdź połączenia sygnałów', 'Sprawdź połączenia sygnałów w scenie connections.tscn'), ('Sprawdź konflikty klas', 'Sprawdź konflikty globalnych klas Godot'), ('Sprawdź cykle skryptów', 'Sprawdź cykle zależności skryptów Godot'), ('Znajdź komunikat błędu', 'Znajdź komunikat błędu Brak pliku w projekcie'), ('Odczytaj znalezione miejsce', 'Pokaż miejsce 1'), ('Zmień wybrany komunikat', 'Zmień ten komunikat na „Nie znaleziono pliku”')]
NEW_EXAMPLES['codzienne'] = [('Wykres sum z pliku CSV', 'Zrób wykres kolumny kwota według kolumny kategoria w pliku finanse.csv')]
LATEST={'internet': [('Zweryfikuj wcześniejszy publiczny temat', 'Sprawdź to w internecie'), ('Zbadaj nowy aspekt poprzedniego tematu', 'A jakie są wymagania sprzętowe?')], 'github': [('Oceń publiczne repozytorium i README', 'Sprawdź repozytorium godotengine/godot czy jest aktywne')], 'grafika': [('Powiel część szkicu', 'Powiel część slupek szkicu 3D jako prawy 20 cm w prawo'), ('Przesuń część szkicu', 'Przesuń część prawy szkicu 3D o 4 cm w prawo'), ('Usuń część szkicu (nie plik)', 'Usuń część prawy ze szkicu 3D'), ('Wytnij prostokąt z PNG', 'Wytnij fragment z pliku atlas.png x 3 y 2 szerokość 6 wysokość 5'), ('Porównaj geometrię modeli GLB', 'Porównaj modele GLB przed.glb i po.glb'), ('Obróć część szkicu', 'Obróć część deska szkicu 3D o 45 stopni wokół pionu'), ('Rozmieść część w narożnikach', 'Rozstaw część slupek szkicu 3D w czterech narożnikach części podstawa z marginesem 5 cm'), ('Porównaj budżet tekstur GLB', 'Porównaj pamięć tekstur GLB przed.glb i po.glb')], 'pliki': [('Znajdź i przygotuj poprawkę brakującego zasobu', 'Napraw brakujący zasób w skrypcie controller.gd'), ('Sprawdź identyczne dane zasobów', 'Znajdź duplikaty zasobów w projekcie'), ('Znajdź użycie zasobu', 'Gdzie używany jest zasób textures/icon.png'), ('Znajdź źródło błędu zasobu Godot', 'Napraw błąd Godot: Failed loading resource: res://old/icon.png'), ('Audyt brakujących zasobów i propozycja poprawki', 'Znajdź i napraw brakujące zasoby Godot'), ('Audyt ustawień eksportu Android', 'Sprawdź eksport Android w Godot'), ('Sprawdź współrzędne UV0', 'Sprawdź UV GLB w pliku model.glb')], 'codzienne': [('Zmierz użycie RAM Boba', 'Ile RAM zużywa Bob?'), ('Zapisz wniosek z potwierdzonej poprawki', 'Zapamiętaj ostatnią poprawkę jako doświadczenie')]}
BATCH62={'internet': [('Porównaj publiczne tematy', 'Porównaj w internecie Godot i Unity pod kątem licencji'), ('Zbadaj nowy aspekt porównania', 'A jakie są wymagania sprzętowe?'), ('Szukaj rozwiązania po analizie logów', 'Poszukaj w internecie rozwiązania błędów z ostatnich logów')], 'github': [('Znajdź i sprawdź gotowy projekt', 'Znajdź gotowe rozwiązanie Godot pathfinding na GitHubie')], 'grafika': [('Audyt GLB na telefon', 'Przeanalizuj model model.glb pod kątem wydajności na telefonie'), ('Zbuduj wieloczęściowy szkic', 'Zbuduj szkic 3D z brył: box baza 30x20x2 cm; walec lewy 4x4x12 cm na części baza 8 cm w lewo; walec prawy 4x4x12 cm na części baza 8 cm w prawo'), ('Sprawdź zestaw map PBR', 'Sprawdź materiał PBR w folderze material'), ('Normalizuj wektory mapy', 'Znormalizuj wektory mapy normalnej w pliku normal.png'), ('Wyrównaj krawędzie tekstury', 'Wyrównaj krawędzie tekstury w pliku texture.png pas 2 px'), ('Porównaj modele w jednej skali', 'Porównaj wizualnie modele GLB small.glb i large.glb z przodu'), ('Dopasuj wysokość i grunt', 'Dopasuj model GLB model.glb do wysokości 180 cm i ustaw na ziemi'), ('Podgląd importowanych map PBR', 'Pokaż materiał PBR z folderu material na kuli')], 'pliki': [('Znajdź brakujące zależności startowe', 'Dlaczego projekt Godot nie startuje?'), ('Porównaj logi awarii', 'Porównaj awarie w logach old.log i new.log'), ('Sprawdź zależności Python', 'Sprawdź, czego brakuje do uruchomienia main.py'), ('Przygotuj manifest zależności Python', 'Przygotuj poprawkę requirements.txt dla main.py'), ('Ułóż plan naprawy startu', 'Zaplanuj naprawę startu Godot'), ('Sprawdź gotowość na telefon', 'Czy projekt Godot jest gotowy na telefon?'), ('Zapisz punkt kontrolny kodu', 'Zapisz punkt kontrolny kodu projektu')], 'codzienne': [('Zapisz lokalne zadanie projektu', 'Dodaj zadanie do projektu: Popraw model drzewa')]}
QUERIES={'internet':'do internetu','github':'do githuba','grafika':'do grafiki','pliki':'do plików','codzienne':'codzienne'}
def request(text):
 search=catalog_search059.request(text)
 if search is not None:return search
 t=fold(text).rstrip(' ?!.')
 if t in ('pokaz nowe polecenia','pokaz nowe polecenia 0.62','pokaz polecenia 0.62'):return 'batch62:menu'
 batch=re.fullmatch(r'pokaz (?:nowe )?polecenia 0\.62(?: do)? (internetu|githuba|grafiki|plikow|codzienne)',t)
 if batch:return 'batch62:'+{'internetu':'internet','githuba':'github','grafiki':'grafika','plikow':'pliki','codzienne':'codzienne'}[batch[1]]
 if t in ('pokaz nowe polecenia 0.61','pokaz polecenia 0.61'):return 'latest:menu'
 if t=='pokaz nowe polecenia 0.60':return 'new:menu'
 latest=re.fullmatch(r'pokaz (?:nowe )?polecenia 0\.61(?: do)? (internetu|githuba|grafiki|plikow|codzienne)',t)
 if latest:return 'latest:'+{'internetu':'internet','githuba':'github','grafiki':'grafika','plikow':'pliki','codzienne':'codzienne'}[latest[1]]
 m=re.fullmatch(r'pokaz nowe polecenia(?: do)? (internetu|githuba|grafiki|plikow|codzienne)',t)
 if m:return 'new:'+{'internetu':'internet','githuba':'github','grafiki':'grafika','plikow':'pliki','codzienne':'codzienne'}[m[1]]
 if t in ('pokaz polecenia','pokaz przykladowe polecenia','jakie polecenia moge wpisac'):return 'menu'
 m=re.fullmatch(r'(?:pokaz (?:przykladowe )?polecenia(?: do)?|co potrafisz z) (internetu|internetem|githuba|githubem|grafiki|grafika|plikow|plikami|codzienne)',t)
 if not m:return None
 return {'internetu':'internet','internetem':'internet','githuba':'github','githubem':'github','grafiki':'grafika','grafika':'grafika','plikow':'pliki','plikami':'pliki','codzienne':'codzienne'}[m[1]]
def rows(cat):
 if isinstance(cat,str) and cat.startswith('search:'):return catalog_search059.rows(cat[7:],[(l,m,k) for table in (EXAMPLES,NEW_EXAMPLES,LATEST,BATCH62) for k,items in table.items() for l,m in items])
 if cat=='batch62:menu':return [{'label':v,'message':'Pokaż polecenia 0.62 '+QUERIES[k]} for k,v in CATS.items()]
 if isinstance(cat,str) and cat.startswith('batch62:'):return [{'label':l,'message':m} for l,m in BATCH62.get(cat[8:],[]) ]
 if cat=='latest:menu':return [{'label':v,'message':'Pokaż polecenia 0.61 '+QUERIES[k]} for k,v in CATS.items()]
 if isinstance(cat,str) and cat.startswith('latest:'):return [{'label':l,'message':m} for l,m in LATEST.get(cat[7:],[])]
 if cat=='new:menu':return [{'label':v,'message':'Pokaż nowe polecenia '+QUERIES[k]} for k,v in CATS.items()]
 if isinstance(cat,str) and cat.startswith('new:'):return [{'label':l,'message':m} for l,m in NEW_EXAMPLES.get(cat[4:],[])]
 if cat=='menu':return [{'label':v,'message':'Pokaż polecenia '+QUERIES[k]} for k,v in CATS.items()]
 return [{'label':l,'message':m} for l,m in EXAMPLES.get(cat,[])]
def answer(cat):
 if isinstance(cat,str) and cat.startswith('search:'):
  result=rows(cat)
  if not result:return 'Nie znalazłem pasującego przykładu. Napisz np. „Znajdź polecenia do kolizji Godot” lub „Pokaż polecenia”. Niczego nie uruchamiam.'
  return 'Pasujące przykładowe polecenia: '+str(len(result))+' (maks. 8). Kliknij, dostosuj nazwy i wyślij. Sam wybór niczego nie uruchamia.\n'+'\n'.join(r['message'] for r in result)
 if cat=='batch62:menu':return 'Wybierz temat 20 nowych funkcji i poprawek Boba 0.62. Kliknięcie tylko wstawia polecenie.'
 if isinstance(cat,str) and cat.startswith('batch62:') and cat[8:] in CATS:return 'Przykłady 0.62: '+CATS[cat[8:]]+'. Dostosuj nazwy i wyślij. Sam wybór niczego nie uruchamia.\n'+'\n'.join(r['message'] for r in rows(cat))
 if cat=='latest:menu':return 'Wybierz temat 20 nowych funkcji i poprawek Boba 0.61. Kliknięcie tylko wstawia polecenie.'
 if isinstance(cat,str) and cat.startswith('latest:') and cat[7:] in CATS:return 'Przykłady 0.61: '+CATS[cat[7:]]+'. Dostosuj nazwy i wyślij. Sam wybór niczego nie uruchamia.\n'+'\n'.join(r['message'] for r in rows(cat))
 if cat=='new:menu':return 'Wybierz temat nowych poleceń Boba 0.60. Kliknięcie tylko wstawia polecenie do pola wiadomości.'
 if cat=='menu':return 'Wybierz temat przykładów: internet, GitHub, grafika, pliki lub codzienne sprawy. Kliknięcie tylko wstawia polecenie do pola wiadomości. Wyślij je świadomie. Napisz „Pokaż nowe polecenia”, aby zobaczyć funkcje 0.62.'
 if isinstance(cat,str) and cat.startswith('new:') and cat[4:] in CATS:return 'Nowe przykładowe polecenia 0.60: '+CATS[cat[4:]]+'. Dostosuj nazwy i wyślij. Sam wybór niczego nie uruchamia.\n'+'\n'.join(r['message'] for r in rows(cat))
 lines=['Przykładowe polecenia: '+CATS[cat]+'.','Kliknij przykład, dostosuj nazwy i wyślij. Sam wybór niczego nie uruchamia.']
 if cat in ('grafika','pliki'):lines.append('Przykłady z plikami wymagają wybranego folderu i istniejących plików wejściowych.')
 if cat in ('internet','github'):lines.append('Publiczne odczyty wymagają internetu; nie sprawdzałem teraz połączenia. Niektóre kolejne polecenia wymagają wcześniejszego wyniku.')
 if cat=='codzienne':lines.append('Lista zadań jest lokalna, nie jest automatycznym harmonogramem.')
 lines.extend(r['message'] for r in rows(cat));return '\n'.join(lines)
def anchor(cat):return {'kind':'tool_catalog058','category':cat}
def current(a):return rows(a.get('category')) if isinstance(a,dict) and a.get('kind')=='tool_catalog058' and (a.get('category') in [*CATS,'menu','new:menu','latest:menu','batch62:menu',*('batch62:'+k for k in CATS),*('new:'+k for k in CATS),*('latest:'+k for k in CATS)] or isinstance(a.get('category'),str) and a['category'].startswith('search:') and len(a['category'])<=67) else []
