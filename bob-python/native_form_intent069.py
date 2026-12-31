"""Natural typed field schema and contextual native-form build controls.

Only the allowlisted form generator is authorized. User labels are data, not
source code. Complete parsing required before creating any source artifact.
Existing HTML forms and DOCX reader retain their own routers.
"""
import re,base64
import app_intent069 as common
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
KIND="native_form069";PLAN_KIND="native_form_plan069"
SHADOW={"kind":common.KIND,"source_sha":"a"*64,"archive_sha":"b"*64,"build_state":"source_ready"}
MARKER=re.compile(r"(?iu)\b(?:z\s+polami|pola|pole(?!\s+(?:tekstowe|liczbowe|daty)\b)|rubryki|rubrykami|pól)\b\s*[:=]?\s*")
PLATFORM_ORIG=re.compile(r"(?iu)\b(?:na androida|na androidzie|dla androida|pod androida|na android|na telefon z androidem|na smartfon z androidem|na urządzenie z androidem)\b")
PLATFORM=re.compile(rf"\b(?:{common.PLATFORM}|android)\b")
MAKE=re.compile(rf"^{common.MAKE} (?:mi |dla mnie )?")
FORM_TARGET=re.compile(r"^(?:(?:prosty |prosta |lokalny |lokalna |mobilny |mobilna )?)(?:formularz(?: danych)?|apk formularza|plik apk formularza|aplikacje|apke|program)\b")
FORM_NOUN=re.compile(r"^(?:formularz(?: danych)?|apk formularza|plik apk formularza)$")
PURPOSE=re.compile(r"(?:do (?:zapisywania|zapisu|wpisywania|wprowadzania|rejestrowania|prowadzenia|ewidencji|zbierania|notowania|gromadzenia|uzupelniania) (?:[a-z0-9-]+(?: [a-z0-9-]+){0,5})|(?:na|dla) (?:[a-z0-9-]+(?: [a-z0-9-]+){0,4})|(?:[a-z0-9-]+(?: [a-z0-9-]+){0,4}))")
DATA_PURPOSE=re.compile(r"^do (?:zapisywania|zapisu|wpisywania|wprowadzania|rejestrowania|prowadzenia|ewidencji|zbierania|notowania|gromadzenia|uzupelniania)\b")
SUPPORTED_HEAD_TAIL=re.compile(r"(?: (?:lokalnie|offline|bez internetu|z zapisem lokalnym|z lokalnym zapisem|z eksportem csv|z zapisem do csv))$")
SUPPORTED_FIELDS_TAIL=re.compile(r"(?iu)(?:[,;]?\s+(?:i|oraz)\s+)(?:eksport(?:em)? (?:do )?csv|zapis(?:em)? (?:do )?csv|pobieranie csv|zapis lokalny|lokalny zapis|bez internetu|offline)\s*$")
# Extra clauses must not become field names. Disallow private values, paths,
# arbitrary instructions and external actions; exact supported CSV suffix only.
EXTRA=re.compile(r"\b(?:wyslij\w*|przeslij\w*|udostepnij\w*|opublikuj\w*|wrzuc\w*|github\w*|nadpisz\w*|usun\w*|skasuj\w*|zainstal\w*|wgraj\w*|wykonaj\w*|uruchom\w*|pobierz\w*|synchroniz\w*|zapisz\w*|zbuduj\w*|skompiluj\w*|otworz\w*|wczytaj\w*|potem|nastepnie|haslo\w*|password\w*|token\w*|secret\w*|pesel|credential\w*)\b")
LABEL_RE=re.compile(r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 _-]{0,35}")
TYPE_SUFFIX=re.compile(r"(?iu)^(.+?)\s*(?:\((tekst|liczba|data)\)|:\s*(tekst|liczba|data)|\s+(?:jako |typ )?(tekst|liczba|data))$")
TYPE_PREFIX=re.compile(r"(?iu)^(?:pole\s+(tekstowe|liczbowe|daty)\s+|(tekst|liczba|data)\s*:\s*)(.+)$")
SPOKEN=re.compile(r"\b(?:napisz\w*|opowiedz\w*|powiedz\w*|sprawdz\w*|zrob\w*|stworz\w*|co|jak|czy|dlaczego|prosze|dziekuje|hej|ok|tak|nie|teraz|witam|czesc|chce|mozesz|potrafisz)\b")
NUMERIC=re.compile(r"(?:kwota|cena|koszt|stawka|wartosc|suma|przychod|dochod|wydatek|ilosc|liczba|waga|wysokosc|szerokosc|dlugosc)(?: [a-z0-9-]+){0,3}")
DATE=re.compile(r"(?:data|termin)(?: [a-z0-9-]+){0,3}")
FIELDS_ASK="Jakie pola ma mieć ten formularz? Napisz np. „Nazwa, Kwota (liczba), Data (data), Uwagi”. Zwykłe pola potraktuję jako tekst; oczywiste kwoty/liczby i daty rozpoznam, a typ możesz podać jawnie. Dane będą zapisywane lokalnie, z eksportem CSV. Nie tworzę jeszcze źródeł."
FIELDS_HOLD="Nie potwierdziłem jednoznacznego, bezpiecznego zestawu pól. Podaj od 1 do 8 różnych nazw pól i opcjonalnie typ: tekst, liczba albo data. Nie tworzę programu z dodatkowych poleceń, prywatnych danych ani nieznanych typów."
READY_INFO="Mogę przygotować ten lokalny formularz z dokładnie tymi polami. Nie uruchomiłem tworzenia źródeł ani kompilacji."
PENDING_BUILD="Najpierw podaj pola formularza. Do tej pory nie potwierdziłem źródeł ani APK."
FORM_INFO="Mogę przygotować lokalny formularz Android z Twoimi polami, zapisem wpisów w urządzeniu i eksportem CSV. APK wymaga osobnej lokalnej kompilacji; instalacja to osobne działanie."
def active(a):
 return isinstance(a,dict) and set(a)=={"kind","source_sha","archive_sha","build_state"} and a.get("kind")==KIND and a.get("build_state") in ("source_ready","apk_ready") and isinstance(a.get("source_sha"),str) and re.fullmatch(r"[a-f0-9]{64}",a["source_sha"]) is not None and isinstance(a.get("archive_sha"),str) and re.fullmatch(r"[a-f0-9]{64}",a["archive_sha"]) is not None
def plan(mode,fields=None):
 if mode not in ("create","create_build"):raise ValueError(FIELDS_HOLD)
 return {"kind":PLAN_KIND,"mode":mode,"fields":fields}
def valid_plan(a):
 if not isinstance(a,dict) or set(a)!={"kind","mode","fields"} or a.get("kind")!=PLAN_KIND or a.get("mode") not in ("create","create_build"):return False
 if a["fields"] is None:return True
 try:return fields_parse(typed_body(a["fields"]))==a["fields"]
 except (ValueError,TypeError,KeyError):return False
def typed_body(fields):
 if not isinstance(fields,list) or not 1<=len(fields)<=8:raise ValueError(FIELDS_HOLD)
 if any(not isinstance(f,dict) or set(f)!={"label","type"} or not isinstance(f["label"],str) or f["type"] not in ("tekst","liczba","data") for f in fields):raise ValueError(FIELDS_HOLD)
 return ", ".join(f["label"]+" ("+f["type"]+")" for f in fields)
def fields_parse(raw):
 if not isinstance(raw,str) or not raw.strip() or len(raw)>300 or any(ord(c)<32 for c in raw):raise ValueError(FIELDS_HOLD)
 clean=raw.strip()
 while True:
  trimmed=SUPPORTED_FIELDS_TAIL.sub("",clean,count=1)
  if trimmed==clean:break
  clean=trimmed.strip()
 if sensitive(clean) or scrub(clean)!=clean or EXTRA.search(fold(clean)) or re.search(r"[/\\=@\[\]{}<>]|\b\d{3,}\b",clean):raise ValueError(FIELDS_HOLD)
 # Preserve the common composite label 'imię i nazwisko' (one field).
 protected=re.sub(r"(?iu)\bimi[eę]\s+i\s+nazwisko\b",lambda m:m.group(0).replace(" ","\x01"),clean)
 parts=re.split(r"(?iu)\s*[,;]\s*|\s+(?:i|oraz)\s+",protected)
 # Type suffix/prefix and inference are only label descriptors, not code.
 fields=[];seen=set()
 for part in parts:
  text=" ".join(part.replace("\x01"," ").strip().split())
  m=TYPE_SUFFIX.fullmatch(text);prefix=TYPE_PREFIX.fullmatch(text) if m is None else None
  if m:label=m[1].strip();kind=next(x for x in m.groups()[1:] if x is not None).lower()
  elif prefix:
   label=prefix[3].strip();word=fold(prefix[1] or prefix[2]);kind={"tekstowe":"tekst","liczbowe":"liczba","daty":"data"}.get(word,word)
  else:
   label=text;k=fold(label);kind="data" if DATE.fullmatch(k) else "liczba" if NUMERIC.fullmatch(k) else "tekst"
  key=fold(label)
  if not LABEL_RE.fullmatch(label) or key in seen or EXTRA.search(key) or SPOKEN.search(key) or key in ("tekst","liczba","csv","apk","android","tak","ok","nie","dziekuje"):raise ValueError(FIELDS_HOLD)
  seen.add(key);fields.append({"label":label,"type":kind})
 if not 1<=len(fields)<=8:raise ValueError(FIELDS_HOLD)
 # Independent existing schema validator. The actual native generator repeats it.
 from form_app064 import parse
 if parse(typed_body(fields))!=fields:raise ValueError(FIELDS_HOLD)
 return fields
def display(fields):return ", ".join(f["label"]+" ("+f["type"]+")" for f in fields)
def head_form(head,platform_tail=False):
 t=" ".join(fold(head).split()).rstrip(" .!?")
 t=common.LEAD.sub("",t,count=1)
 modal=common.MODAL.match(t);body=t[modal.end():] if modal else t
 personal=bool(common.PERSON.match(body));body=common.PERSON.sub("",body,count=1)
 personal=personal or bool(re.match(rf"{common.MAKE} (?:mi|dla mnie)\b",body))
 verb=MAKE.match(body)
 if not verb:return None
 rest=body[verb.end():]
 has_platform=platform_tail or bool(PLATFORM.search(rest)) or bool(re.match(r"(?:plik )?apk formularza\b",rest))
 if not has_platform:return None
 # Remove only one exact platform descriptor. Nothing else is silently ignored.
 rest=" ".join(PLATFORM.sub("",rest,count=1).split())
 while True:
  tmp=SUPPORTED_HEAD_TAIL.sub("",rest,count=1)
  if tmp==rest:break
  rest=tmp.strip()
 match=FORM_TARGET.match(rest)
 if not match:return None
 target=match.group(0);purpose=rest[match.end():].strip()
 stripped=re.sub(r"^(?:prosty|prosta|lokalny|lokalna|mobilny|mobilna) ","",target)
 form=bool(FORM_NOUN.fullmatch(stripped))
 if not form and not DATA_PURPOSE.match(purpose):return None
 if purpose and not PURPOSE.fullmatch(purpose):return None
 if purpose and not DATA_PURPOSE.match(purpose) and (re.match(r"^(?:z|bez)\b|^do [a-z]+(?:ania|enia|owania|ywania)\b",purpose) or re.search(r"\b(?:i|oraz)\b",purpose)):return None
 if EXTRA.search(rest) or re.search(r"\b(?:docx|html|pdf|logowa\w*|login\w*)\b",rest):return None
 mode="create_build" if "apk formularza" in stripped else "create"
 return mode,bool(modal and not personal)
def new_goal(text):
 # Preserve the original field labels. The head parser folds only instruction.
 if not isinstance(text,str) or not text.strip() or len(text)>500:return None
 clean=text.strip().rstrip(" .!?")
 marker=MARKER.search(clean);raw=None;head=clean
 if marker:
  head=clean[:marker.start()].strip().rstrip(",:; ")
  raw=clean[marker.end():].strip()
 elif ":" in clean:
  head,raw=clean.split(":",1);head=head.strip();raw=raw.strip()
 tail=False
 if raw is not None:
  pm=PLATFORM_ORIG.search(raw)
  if pm and not raw[pm.end():].strip(" .!?"):
   tail=True;raw=raw[:pm.start()].strip(" ,;")
 parsed=head_form(head,tail)
 if not parsed:
  # A mixed new form creation cannot fall through as unrelated ordinary
  # programming simply because its extra action made the head invalid.
  folded=" ".join(fold(head).split());lead=common.LEAD.sub("",folded,count=1)
  modal=common.MODAL.match(lead);lead=lead[modal.end():] if modal else lead;lead=common.PERSON.sub("",lead,count=1)
  verb=MAKE.match(lead)
  if verb and (tail or PLATFORM.search(lead)) and not re.search(r"\bhtml\b",lead):
   remainder=" ".join(PLATFORM.sub("",lead[verb.end():],count=1).split())
   target=FORM_TARGET.match(remainder)
   if target and "formularz" in target.group(0):return "hold","create",None
  return None
 mode,info=parsed
 if sensitive(text) or scrub(text)!=text:return ("hold",mode,None)
 if not raw:return ("ask",mode,None)
 try:fields=fields_parse(raw)
 except ValueError:return ("hold",mode,None)
 return ("info" if info else mode,mode,fields)
def request(text,prior=None):
 fresh=new_goal(text)
 if fresh:return fresh
 if not isinstance(text,str) or not text.strip() or len(text)>500:return None
 if active(prior):
  control=common.classify(text,SHADOW)
  # Never intercept a new explicit DOCX creation or unrelated other scope.
  if control=="hold":
   body=common.LEAD.sub(""," ".join(fold(text).split()),count=1);modal=common.MODAL.match(body);body=body[modal.end():] if modal else body;body=common.PERSON.sub("",body,count=1)
   if common.APP_HEAD.match(body):return None
  if control in ("build","build_info","status","test","install_info","hold"):
   return control,"create",None
 if valid_plan(prior):
  control=common.classify(text,SHADOW)
  if control in ("build","build_info","status","test","install_info"):
   if prior["fields"] is None:return "ask",prior["mode"],None
   if control=="build":return "create_build","create_build",prior["fields"]
   if control=="status":return "create","create",prior["fields"]
   return "info",prior["mode"],prior["fields"]
  # Only an explicit field marker or a structured field list is a response.
  clean=text.strip().rstrip(" .!?");m=MARKER.match(clean)
  raw=clean[m.end():] if m else clean
  if not m and SPOKEN.search(fold(raw)):return None
  if m or re.search(r"[,;]|\b(?:i|oraz)\b",fold(raw)) or TYPE_SUFFIX.fullmatch(raw) or TYPE_PREFIX.fullmatch(raw):
   try:fields=fields_parse(raw)
   except ValueError:return "hold",prior["mode"],None
   return prior["mode"],prior["mode"],fields
 return None

def route(chat,text,prior):
 if active(prior) or valid_plan(prior):
  last=chat.db.execute("SELECT context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
  if last and last[0]:prior=None
 if active(prior):
  import native_form_revision069
  revised=native_form_revision069.route(chat,text,prior)
  if revised is not None:return revised
 # A fresh form goal must not inherit the previous form archive or build authority.
 fresh=new_goal(text)
 if fresh is not None:prior=None
 req=fresh if fresh is not None else request(text,prior)
 if req is None:return None
 action,mode,fields=req
 import native_form069 as adapter
 if action in ("create","create_build"):
  return adapter.handle(chat,common.safe_text(text),action,fields=fields)
 if action=="build":return adapter.handle(chat,common.safe_text(text),"build",prior=prior)
 if active(prior) and action in ("build_info","status"):
  return adapter.handle(chat,common.safe_text(text),"status",prior=prior)
 if active(prior) and action in ("test","install_info","hold"):
  raw=adapter.verified_archive(chat,prior)
  chat.add("user",common.safe_text(text))
  if not isinstance(raw,bytes):return chat.result(common.BAD_PRIOR)
  ready=prior["build_state"]=="apk_ready"
  answer=common.HOLD if action=="hold" else (common.APK_TEST if ready else common.SOURCE_TEST) if action=="test" else (common.APK_INSTALL if ready else common.SOURCE_INSTALL)
  return chat.result(answer,anchor=prior,model_archive=base64.b64encode(raw).decode("ascii"))
 chat.add("user",common.safe_text(text))
 if action=="info":return chat.result(READY_INFO+" Pola: "+display(fields)+". Napisz „Przygotuj źródła” lub „Przygotuj APK”.",anchor=plan(mode,fields))
 if action=="ask":return chat.result(PENDING_BUILD+" "+FIELDS_ASK if active(prior) or valid_plan(prior) else FIELDS_ASK,anchor=plan(mode))
 if action=="hold":return chat.result(FIELDS_HOLD,anchor=plan(mode))
 return chat.result(common.BAD_PRIOR)
