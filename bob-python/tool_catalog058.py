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
QUERIES={'internet':'do internetu','github':'do githuba','grafika':'do grafiki','pliki':'do plików','codzienne':'codzienne'}
def request(text):
 search=catalog_search059.request(text)
 if search is not None:return search
 t=fold(text).rstrip(' ?!.')
 if t in ('pokaz polecenia','pokaz przykladowe polecenia','jakie polecenia moge wpisac'):return 'menu'
 m=re.fullmatch(r'(?:pokaz (?:przykladowe )?polecenia(?: do)?|co potrafisz z) (internetu|internetem|githuba|githubem|grafiki|grafika|plikow|plikami|codzienne)',t)
 if not m:return None
 return {'internetu':'internet','internetem':'internet','githuba':'github','githubem':'github','grafiki':'grafika','grafika':'grafika','plikow':'pliki','plikami':'pliki','codzienne':'codzienne'}[m[1]]
def rows(cat):
 if isinstance(cat,str) and cat.startswith('search:'):return catalog_search059.rows(cat[7:],[(l,m,k) for k,items in EXAMPLES.items() for l,m in items])
 if cat=='menu':return [{'label':v,'message':'Pokaż polecenia '+QUERIES[k]} for k,v in CATS.items()]
 return [{'label':l,'message':m} for l,m in EXAMPLES.get(cat,[])]
def answer(cat):
 if isinstance(cat,str) and cat.startswith('search:'):
  result=rows(cat)
  if not result:return 'Nie znalazłem pasującego przykładu. Napisz np. „Znajdź polecenia do kolizji Godot” lub „Pokaż polecenia”. Niczego nie uruchamiam.'
  return 'Pasujące przykładowe polecenia: '+str(len(result))+' (maks. 8). Kliknij, dostosuj nazwy i wyślij. Sam wybór niczego nie uruchamia.\n'+'\n'.join(r['message'] for r in result)
 if cat=='menu':return 'Wybierz temat przykładów: internet, GitHub, grafika, pliki lub codzienne sprawy. Kliknięcie tylko wstawia polecenie do pola wiadomości. Wyślij je świadomie.'
 lines=['Przykładowe polecenia: '+CATS[cat]+'.','Kliknij przykład, dostosuj nazwy i wyślij. Sam wybór niczego nie uruchamia.']
 if cat in ('grafika','pliki'):lines.append('Przykłady z plikami wymagają wybranego folderu i istniejących plików wejściowych.')
 if cat in ('internet','github'):lines.append('Publiczne odczyty wymagają internetu; nie sprawdzałem teraz połączenia. Niektóre kolejne polecenia wymagają wcześniejszego wyniku.')
 if cat=='codzienne':lines.append('Lista zadań jest lokalna, nie jest automatycznym harmonogramem.')
 lines.extend(r['message'] for r in rows(cat));return '\n'.join(lines)
def anchor(cat):return {'kind':'tool_catalog058','category':cat}
def current(a):return rows(a.get('category')) if isinstance(a,dict) and a.get('kind')=='tool_catalog058' and (a.get('category') in [*CATS,'menu'] or isinstance(a.get('category'),str) and a['category'].startswith('search:') and len(a['category'])<=67) else []
