"""Contextual schema revision of an actual verified native form artifact.

Creates a separate local source ZIP, never edits the previous package, its
saved entries, any project files, or a compiled APK. No implicit build/install.
"""
import base64,re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
import native_form_intent069 as intent
import native_form069 as app
LEAD=re.compile(r"(?iu)^(?:(?:bob|a|ale|to|teraz|prosz[eę]|no to)[ ,]+){0,5}(?:(?:czy )?(?:możesz|mozesz|mógłbyś|moglbys|mogłabyś|moglabys|dasz radę|dasz rade) )?(?:(?:mi|dla mnie) )?")
ADD=re.compile(r"(?iu)^(?:dodaj|dodać|dodac) (?:mi )?(?:do (?:tego )?formularza )?pol(?:e|a) (?:o nazwie )?(.+)$")
REMOVE=re.compile(r"(?iu)^(?:usuń|usun|usunąć|usunac|wykreśl|wykresl) (?:mi )?(?:z (?:tego )?formularza )?pole (.+)$")
RENAME=re.compile(r"(?iu)^(?:(?:zmień|zmien|zmienić|zmienic) (?:mi )?nazwę pola|(?:zmień|zmien|zmienić|zmienic) (?:mi )?nazwe pola|przemianuj (?:mi )?pole|nazwij (?:mi )?pole) (.+?) na (.+)$")
TYPE=re.compile(r"(?iu)^(?:(?:zmień|zmien|zmienić|zmienic|ustaw|ustawić|ustawic) (?:mi )?(?:typ|rodzaj) pola|(?:zmień|zmien|ustaw) (?:mi )?pole) (.+?) na (tekst|tekstowe|liczba|liczbę|liczbe|liczbowe|data|datę|date|datowe|typ tekst|typ liczba|typ data)$")
HINT=re.compile(r"(?iu)^(?:dodaj|dodać|dodac|usuń|usun|usunąć|usunac|wykreśl|wykresl|zmień|zmien|zmienić|zmienic|przemianuj|nazwij|ustaw|ustawić|ustawic) (?:mi )?(?:(?:do|z) (?:tego )?formularza|pole|pola|nazwę pola|nazwe pola|typ pola|rodzaj pola|nazwę formularza|nazwe formularza|formularz)\b")
EXTRA=re.compile(r"\b(?:dodaj\w*|usun\w*|wykresl\w*|zmien\w*|przemianuj\w*|nazwij\w*|ustaw\w*|wyslij\w*|przeslij\w*|udostepnij\w*|opublikuj\w*|wrzuc\w*|github\w*|nadpisz\w*|zbuduj\w*|skompiluj\w*|przygotuj\w*|apk|zainstal\w*|wgraj\w*|wykonaj\w*|uruchom\w*|pobierz\w*|synchroniz\w*|zapisz\w*|potem|nastepnie)\b")
HOLD="Nie potwierdziłem jednej dokładnej zmiany pól formularza. Mogę dodać lub usunąć pole, zmienić jego nazwę lub typ (tekst, liczba, data). Nie budowałem APK ani nie zmieniałem poprzedniej aplikacji."
NO_DATA="To osobna wersja źródeł z innym identyfikatorem pakietu. Nie przenosi automatycznie zapisanych wpisów z poprzedniej aplikacji. Poprzedni wynik pozostaje w historii; niczego nie nadpisałem ani nie skompilowałem."
UNCHANGED="Ta zmiana nie zmienia schematu formularza. Zachowałem poprzedni plik; nie przygotowałem nowej wersji ani nie kompilowałem."
BAD_SOURCE="Nie potwierdziłem zachowanego formularza lub jego schematu. Nie przygotowałem zmienionych źródeł ani APK."
def unquote(text):
 s=text.strip()
 pairs={"\"":"\"","'":"'","„":"”","«":"»"}
 if len(s)>=2 and s[0] in pairs and pairs[s[0]]==s[-1]:s=s[1:-1].strip()
 s=" ".join(s.split())
 if not intent.LABEL_RE.fullmatch(s):raise ValueError(HOLD)
 return s
def request(text,prior):
 if not intent.active(prior) or not isinstance(text,str) or not text.strip() or len(text)>350:return None
 clean=LEAD.sub("",text.strip().rstrip(" .!?"),count=1)
 for kind,pattern in (("rename",RENAME),("type",TYPE),("remove",REMOVE),("add",ADD)):
  m=pattern.fullmatch(clean)
  if m:
   args=m.groups()
   if sensitive(text) or scrub(text)!=text or any(EXTRA.search(fold(s)) for s in args):return ("hold",)
   return (kind,*args)
 return ("hold",) if HINT.match(clean) else None
def locate(fields,label):
 value=fold(unquote(label))
 matches=[i for i,f in enumerate(fields) if fold(f["label"])==value]
 if len(matches)!=1:raise ValueError(HOLD)
 return matches[0]
def resolve_rename(fields,left,right):
 # Exact previous field names disambiguate 'Cena na dobę na Stawka'.
 # If two splits match distinct existing fields, require quoted exact label.
 original=left+" na "+right;options=[]
 for m in re.finditer(r"(?iu)\s+na\s+",original):
  try:
   i=locate(fields,original[:m.start()]);label=unquote(original[m.end():])
   options.append((i,label))
  except ValueError:pass
 if len(options)!=1:raise ValueError(HOLD)
 return options[0]
def apply(fields,cmd):
 previous=app.checked(fields)
 new=[dict(f) for f in previous];kind=cmd[0]
 if kind=="add":
  additions=intent.fields_parse(cmd[1]);new.extend(additions)
  change="Dodano: "+intent.display(additions)+"."
 elif kind=="remove":
  i=locate(new,cmd[1]);old=new.pop(i);change="Usunięto pole "+old["label"]+" w nowym formularzu."
 elif kind=="rename":
  i,label=resolve_rename(new,cmd[1],cmd[2]);old=new[i]
  edited=intent.fields_parse(label+" ("+old["type"]+")")
  if len(edited)!=1:raise ValueError(HOLD)
  new[i]=edited[0];change="Zmieniono nazwę pola "+old["label"]+" na "+label+"."
 elif kind=="type":
  i=locate(new,cmd[1]);old=new[i];word=fold(cmd[2]).removeprefix("typ ")
  typed={"tekst":"tekst","tekstowe":"tekst","liczba":"liczba","liczbe":"liczba","liczbowe":"liczba","data":"data","date":"data","datowe":"data"}.get(word)
  if typed is None:raise ValueError(HOLD)
  new[i]={"label":old["label"],"type":typed};change="Zmieniono typ pola "+old["label"]+" na "+typed+"."
 else:raise ValueError(HOLD)
 new=app.checked(new)
 if new==previous:return previous,UNCHANGED
 if app.package_for(new)==app.package_for(previous):raise ValueError(HOLD)
 return new,change
def fields_from_verified(raw,prior):
 if prior["build_state"]=="source_ready":return app.source_fields(raw)
 built=app._built(raw,prior)
 return app.source_fields(built[1]) if built else None
def hold(chat,prior,raw,answer):
 return chat.result(answer,anchor=prior,model_archive=base64.b64encode(raw).decode("ascii"))
def route(chat,text,prior):
 cmd=request(text,prior)
 if cmd is None:return None
 raw=app.verified_archive(chat,prior)
 fields=fields_from_verified(raw,prior) if isinstance(raw,bytes) else None
 chat.add("user",intent.common.safe_text(text))
 if fields is None:return chat.result(BAD_SOURCE)
 try:new,change=apply(fields,cmd)
 except (ValueError,TypeError,KeyError):
  return hold(chat,prior,raw,HOLD+" Potwierdzone pola: "+intent.display(fields)+".")
 if new==fields:return hold(chat,prior,raw,UNCHANGED)
 try:
  result=app.source_archive(new);a=app.anchor(result,"source_ready")
  if app.source_fields(result)!=new or not app.valid_archive(result,a) or result==raw:raise ValueError(BAD_SOURCE)
 except (ValueError,TypeError,OSError,KeyError):
  return hold(chat,prior,raw,BAD_SOURCE)
 return chat.result("Przygotowałem nową wersję źródeł formularza (ZIP). "+change+" Pola: "+intent.display(new)+". "+NO_DATA,anchor=a,model_archive=base64.b64encode(result).decode("ascii"))
