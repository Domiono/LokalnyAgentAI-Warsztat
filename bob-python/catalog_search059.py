"""Curated searchable command examples; purely local, never execute a command."""
import re
from natural_chat import fold
ROWS=[
 ('Wybierz wyniki wyszukiwania','Przeczytaj wyniki 1 i 3','internet research wyniki źródła porównanie'),
 ('Języki repozytorium','Sprawdź języki repozytorium godotengine/godot','github języki kod statystyka'),
 ('Wymiary siatki GLB','Sprawdź wymiary siatek GLB w pliku model.glb','grafika modele rozmiar siatka glb geometria'),
 ('Szukaj tekstur w Commons','Wyszukaj tekstury w Wikimedia Commons wood texture','grafika zdjęcia obraz tekstura wikipedia commons licencja'),
 ('Zamień WAV na mono','Zamień WAV stereo.wav na mono jako output.wav','audio dźwięk wav mono stereo kanał'),
 ('Indeksy siatki GLB','Sprawdź indeksy siatek GLB w pliku model.glb','grafika modele glb siatka geometria indeksy trójkąty'),
 ('Kształty kolizji Godot','Sprawdź kształty kolizji w scenie town.tscn','godot gra kolizja kształt scena fizyka'),
 ('Sprawdź model OBJ','Sprawdź model OBJ w pliku model.obj','grafika modele obj geometria indeksy siatka'),
 ('Wyodrębnij kanał PNG','Wyodrębnij kanał G z texture.png jako roughness.png','grafika tekstura png kanał kolor roughness'),
 ('Sprawdź mapę normalną','Sprawdź wektory mapy normalnej RGB w pliku normal.png','grafika tekstura png normalna wektor'),
 ('Porównaj rewizje GitHub','Porównaj commity w repozytorium Domiono/LokalnyAgentAI-Warsztat c8e777c976c2a8db9130d99f466c5b46ad489f72 z 71bb328536d72567af20b430c4ffc3335ef8f2ab','github kod commity rewizje zmiany porównaj'),
 ('Wagi szkieletu modelu','Sprawdź wagi szkieletu GLB w pliku model.glb','grafika glb szkielet skinning animacja postać'),
 ('Duplikaty UID Godot','Sprawdź duplikaty UID w projekcie Godot','godot gra kod uid identyfikator duplikaty'),
 ('Pakiet Python w PyPI','Sprawdź dystrybucje pakietu godot-parser w PyPI','programowanie python pypi pakiet biblioteka wersja internet'),
 ('Wygładź brzegi WAV','Dodaj wyciszenie początku i końca 10 ms w voice.wav jako output.wav','audio dźwięk wav fade wyciszenie początek koniec'),
 ('Grupy w scenie Godot','Sprawdź grupy skryptu demo.gd w scenie town.tscn','godot gra kod grupa skrypt scena'),
 ('Maski kolizji Godot','Sprawdź maski kolizji Player i Prop w scenie masks.tscn','godot gra kolizja warstwa maska fizyka'),
 ('Pakiet JavaScript w npm','Sprawdź zależności pakietu vite w npm','programowanie javascript npm node pakiet biblioteka wersja internet'),
 ('Metadane obrazów WebP','Sprawdź metadane WebP w pliku texture.webp','grafika tekstura obraz webp alfa wymiary animacja'),
]
STOP={'do','w','z','i','na','jak','dla','o','po','mi','sie','czy','chce','mogę','moge','prosze'}
def query(text):
 t=fold(text).strip().rstrip(' ?!.')
 if not re.fullmatch(r'[a-z0-9 -]{2,60}',t) or re.search(r'(?i)secret|token|password|credential|private.key|pesel|haslo',t):return None
 terms=[v for v in re.findall(r'[a-z0-9]+',t) if v not in STOP and len(v)>=2]
 return ' '.join(terms) if terms and len(terms)<=6 else None
def request(text):
 t=fold(text).strip().rstrip(' ?!.')
 m=re.fullmatch(r'(?:znajdz|wyszukaj|poszukaj) (?:przykladowe )?polecenia(?: do| dotyczace| dla)? (.+)',t)
 return 'search:'+(query(m[1]) or '') if m else None
def rows(q,previous):
 key=query(q)
 if not key:return []
 terms=key.split();out=[];seen=set()
 for label,message,tags in [*ROWS,*previous]:
  tokens=re.findall(r'[a-z0-9]+',fold(label+' '+tags+' '+message))
  # exact or three-character common stem; intentionally no edit-distance guessing.
  if all(any(v==t or len(v)>=3 and len(t)>=3 and (t.startswith(v) or v.startswith(t) or v[:max(3,min(len(v),len(t))-1)]==t[:max(3,min(len(v),len(t))-1)]) for t in tokens) for v in terms):
   if message not in seen:out.append({'label':label,'message':message});seen.add(message)
  if len(out)==8:break
 return out
