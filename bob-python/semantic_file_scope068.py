"""Conservative semantic family discovery using only selected-project metadata."""
import os,re
from pathlib import Path
from natural_chat import fold
from program_adapters import safe_path,clean_part
from personal_memory import sensitive
from project_read import scrub
from artifact_intent065 import PATH
FAMILIES={
 'audio':('.wav',('.wav','.mp3','.ogg','.flac','.aac','.m4a','.opus','.aiff','.aif','.wma'),r'\b(?:dzwiek\w*|nagran\w*|audio|muzyk\w*|sciezk\w* dzwiek\w*)\b',r'\b(?:trzeszcz\w*|przester\w*|szum\w*|za cich\w*|za glosn\w*|uszkodz\w*|nie dziala\w*|nie slychac)\b','cyfrowa struktura i próbki WAV'),
 'image':('.png',('.png','.jpg','.jpeg','.webp','.gif','.tif','.tiff','.bmp','.tga','.exr','.heic','.avif'),r'\b(?:obraz\w*|zdjeci\w*|grafik\w*|tekstur\w*)\b',r'\b(?:rozmaz\w*|rozciagn\w*|uszkodz\w*|nie otwiera\w*|zle wymiar\w*)\b','nagłówek i wymiary PNG'),
 'archive':('.zip',('.zip','.rar','.7z','.tar','.gz','.bz2','.xz'),r'\b(?:archiw\w*|spakowan\w* plik\w*|paczka plik\w*)\b',r'\b(?:uszkodz\w*|nie otwiera\w*|blad\w*)\b','metadane katalogu ZIP bez rozpakowania'),
 'table':('.csv',('.csv','.tsv','.xlsx','.xls','.ods','.parquet'),r'\b(?:tabel\w*|dane tabelaryczn\w*|arkusz\w*)\b',r'\b(?:zle kolumn\w*|niepoprawn\w*|brakuje naglowk\w*|uszkodz\w*)\b','struktura CSV bez wartości pól'),
}
SCOPE=re.compile(r'\b(?:w (?:tym |wybranym |biezacym )(?:projekcie|folderze)|z (?:tego |wybranego |biezacego )(?:projektu|folderu))\b')
INSPECT=re.compile(r'\b(?:sprawdz\w*|przeanaliz\w*|obejrz\w*|ocen\w*|zweryfik\w*|poprawn\w*|czy cos nie tak|wymiar\w*|rozdzielczosc\w*|metadan\w*|struktur\w*|przester\w*|probk\w*)\b')
NOT_FILE=re.compile(r'\b(?:czy moge|czy mam|czy warto|czy potrafi\w*|czy umiem|nadaj\w*|obslug\w*|wyglad\w*|naturaln\w*|w przyszlosci|kiedys|hipotetycz\w*|teoretycz\w*|gdyby\w*|jesli|jezeli|jak uzyc|co to znaczy|co zrobic|jak zrobic|poradz|doradz|inspiracj\w*|podfolder\w*|podkatalog\w*|dwa|dwie|trzy|cztery|piec|szesc|kilka|paru|[2-9])\b')
PRIVATE=re.compile(r'(?:hasl[oa]|kod(?:y)?[_ .-]*dostep|dane[_ .-]*dostepowe|dane[_ .-]*logowania|klucz[_ .-]*prywatn|prywatn[ye][ _-]*klucz|klucz[ey]?[ _-]*api|api[ _-]*key|access[ _-]*key|credential|token|password|secret|private_key)')
# New inferred targets require a single explicit diagnostic intent. Other
# actions are not silently reduced to an unrelated local inspection.
MIXED=re.compile(r"\b(?:zmniejsz\w*|powieksz\w*|popraw(?:cie)?|napraw\w*|przerob\w*|dodaj\w*|wstaw\w*|usun\w*|zmien\w*|wytnij\w*|przytnij\w*|wyeksportuj\w*|konwertuj\w*|w internecie|online|w sieci|na github\w*|wyszukaj\w*|pobierz\w*|stworz\w*|zrob\w*|udostepnij\w*)\b|\b(?:i|a potem|nastepnie|pozniej|oraz)\s+(?!(?:czy|jakie|ile|sprawdz\w*|ocen\w*|zweryfik\w*)\b)[a-z]+")
def mixed(text):return bool(MIXED.search(text))
# Metadata labeled private/personal/confidential is not implicit authority.
PERSONAL_LABEL=re.compile(r"(?:^|[/_. -])(?:prywatn[a-z]*|osobist[a-z]*|poufn[a-z]*|private|confidential|dane[_ .-]*osobow[a-z]*|personal[_ .-]*(?:data|notes|records?))(?=$|[/_. -])")
def infer(text):
 if not isinstance(text,str) or not text.strip() or len(text)>1600:return None
 t=' '.join(fold(text).split())
 if PATH.search(text) or not SCOPE.search(t) or NOT_FILE.search(t) or sensitive(text) or scrub(text)!=text:return None
 # Explicit format words belong to established exact-format/unsupported routes.
 all_ext={e[1:] for _,exts,*_ in FAMILIES.values() for e in exts}
 if any(re.search(r'(?<![a-z0-9])'+re.escape(x)+r'(?![a-z0-9])',t) for x in all_ext):return None
 found=[key for key,(_,_,noun,_,_) in FAMILIES.items() if re.search(noun,t)]
 if len(found)!=1:return None
 key=found[0]
 return key if INSPECT.search(t) or re.search(FAMILIES[key][3],t) else None
def supported(family):return FAMILIES[family][0]
def eligible_name(path):
 return isinstance(path,str) and 1<=len(path)<=200 and len(path.split('/'))<=8 and not sensitive(path) and scrub(path)==path and not PRIVATE.search(fold(path)) and not PERSONAL_LABEL.search(fold(path)) and all(clean_part(p) and re.fullmatch(r'[A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż_ .-]+',p) and p==p.strip() and not p.endswith('.') for p in path.split('/'))
def valid_choices(family,paths):
 return family in FAMILIES and isinstance(paths,(tuple,list)) and 1<=len(paths)<=10 and all(eligible_name(p) and Path(p).suffix.lower() in FAMILIES[family][1] for p in paths) and list(paths)==sorted(set(paths),key=lambda p:(p.casefold(),p))
def inventory(chat,family,cancelled):
 return inventory_exts(chat,FAMILIES[family][1],cancelled)
def inventory_exts(chat,exts,cancelled):
 """scandir iteration bounded before accumulating names; zero content reads."""
 root=chat.s.w.root;out=[];stack=[(Path(root),0)];dirs=entries=0;limited=False
 try:
  while stack:
   if cancelled():raise InterruptedError('metadata cancelled')
   base,depth=stack.pop();dirs+=1
   if dirs>250:return None
   with os.scandir(base) as items:
    for item in items:
     if cancelled():raise InterruptedError('metadata cancelled')
     entries+=1
     if entries>2000:return None
     rel=(Path(base)/item.name).relative_to(root).as_posix()
     if not eligible_name(rel):continue
     if item.is_symlink():continue
     if item.is_dir(follow_symlinks=False):
      try:safe_path(root,rel,must_exist=False)
      except (ValueError,OSError):continue
      if depth>=4:limited=True;continue
      stack.append((Path(base)/item.name,depth+1));continue
     if Path(item.name).suffix.lower() not in exts or not item.is_file(follow_symlinks=False):continue
     safe_path(root,rel);out.append(rel)
     if len(out)>10:return None
 except InterruptedError:raise
 except (OSError,ValueError,TypeError):return None
 if limited or len({p.casefold() for p in out})!=len(out):return None
 return sorted(set(out),key=lambda p:(p.casefold(),p))
def scan(chat,family):
 import research_stop059
 with research_stop059.local_goal_window068() as cancelled:return inventory(chat,family,cancelled)
def label(family,path):return FAMILIES[family][4] if Path(path).suffix.lower()==supported(family) else 'brak lokalnego pomiaru tego formatu'
