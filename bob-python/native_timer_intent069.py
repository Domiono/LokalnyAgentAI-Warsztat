"""Natural Android countdown/stopwatch application goal. No scheduler or background alarm."""
import re,base64
import app_intent069 as common
from natural_chat import fold
from native_timer069 import checked as adapter_checked
KIND="native_timer069";PLAN_KIND="native_timer_plan069"
ASK="Jakie czasy ma mieć minutnik? Podaj od 1 do 8 nazw i czasów, np. „Praca: 25 minut, Przerwa: 5 minut”, albo napisz „sam stoper”. Obsługuje od 1 sekundy do 24 godzin. Nie przygotowałem jeszcze źródeł."
HOLD="Nie potwierdziłem bezpiecznego zestawu czasów. Podaj od 1 do 8 różnych nazw i czasy od 1 sekundy do 24 godzin, bez dodatkowych poleceń, albo „sam stoper”. Nie tworzę programu z prywatnych danych."
INFO="Mogę przygotować ten lokalny minutnik i stoper. Nie uruchomiłem tworzenia źródeł ani kompilacji."
PENDING="Nie powstały jeszcze potwierdzone źródła ani APK."
HEAD=re.compile(rf"^{common.MAKE} (?:mi |dla mnie )?(?:prosty |lokalny |mobilny )?(?:apk (?:minutnika(?: i stopera)?|stopera(?: i minutnika)?)|plik apk (?:minutnika(?: i stopera)?|stopera(?: i minutnika)?)|minutnik(?: i stoper)?|stoper(?: i minutnik)?|timer|aplikacje|program|apke)(?= |$)")
PLATFORM=re.compile(r"\b(?:na androida|na androidzie|dla androida|pod androida|na android|na telefon z androidem|na smartfon z androidem|na urzadzenie z androidem|na telefon)\b")
MARKER=re.compile(r"(?iu)\s+(?:z czasami|z presetami|z ustawieniami|z odliczaniem|czasy|presety|ustawienia|odliczanie)\s*[:=]?\s*")
PURPOSE=re.compile(r"(?:do (?:odmierzania|odliczania|mierzenia|pomiaru) czasu|do (?:odliczania|odmierzania) [a-z0-9 -]{1,60}|[a-z0-9_-]+(?: [a-z0-9_-]+){0,4})")
TIME_PURPOSE=re.compile(r"^do (?:odmierzania|odliczania|mierzenia|pomiaru) czasu\b")
EXTRA=re.compile(r"\b(?:wyslij\w*|przeslij\w*|udostepnij\w*|opublikuj\w*|github\w*|nadpisz\w*|usun\w*|skasuj\w*|zainstal\w*|wgraj\w*|uruchom\w*|wykonaj\w*|pobierz\w*|zapisz\w*|wczytaj\w*|otworz\w*|zbuduj\w*|skompiluj\w*|potem|nastepnie|haslo\w*|pesel\w*|password\w*|token\w*|secret\w*|credential\w*|alarm\w*|powiadom\w*|tle)\b")
SPOKEN=re.compile(r"\b(?:co|jak|czy|dlaczego|hej|ok|tak|nie|teraz|prosze|dziekuje|czesc|chce|mozesz|potrafisz|napisz|powiedz|zrob|sprawdz|przygotuj|ustaw|odlicz)\b")
UNIT=re.compile(r"(\d{1,5})\s*(godzina|godzine|godziny|godzin|godz\.?|h|minuta|minute|minuty|minut|min\.?|m|sekunda|sekunde|sekundy|sekund|sek\.?|s)(?=\s|\d|$)")
LABEL=re.compile(r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9][A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9 _-]{0,47}")
SPLIT=re.compile(r"(?iu)\s*[,;]\s*|\s+(?:i|oraz)\s+")
def normalized(s):return " ".join(fold(s).split()).rstrip(" .!?")
def duration(text):
 t=" ".join(fold(text).split());i=0;total=0;last=86401;parts=0
 while i<len(t):
  m=UNIT.match(t,i)
  if not m:raise ValueError(HOLD)
  n=int(m[1]);u=m[2];mult=3600 if u.startswith("godz") or u=="h" else 60 if u.startswith("min") or u=="m" else 1
  if n<1 or mult>=last or parts and n>=60:raise ValueError(HOLD)
  total+=n*mult;last=mult;parts+=1;i=m.end()
  while i<len(t) and t[i].isspace():i+=1
 if not 1<=total<=86400:raise ValueError(HOLD)
 return total
def parse_presets(raw):
 if not isinstance(raw,str) or not raw.strip() or len(raw)>420 or any(ord(c)<32 for c in raw) or common.safe_text(raw)!=raw:raise ValueError(HOLD)
 if normalized(raw) in ("sam stoper","tylko stoper","bez minutnika"):return []
 if EXTRA.search(normalized(raw)):raise ValueError(HOLD)
 clean=re.sub(r"(?iu)^\s*(?:czasy|presety|ustawienia)\s*[:=]\s*","",raw.strip().rstrip(" .!?"),count=1)
 # A conjunction between time components belongs to the duration; a
 # repeated/non-descending unit then fails duration(), not a second preset.
 clean=re.sub(r"(?iu)(\d\s*(?:godzin(?:a|ę|y)?|godz\.?|h|minut(?:a|ę|y)?|min\.?|m|sekund(?:a|ę|y)?|sek\.?|s))\s+(?:i|oraz)\s+(?=\d)",r"\1 ",clean)
 out=[];seen=set()
 for item in SPLIT.split(clean):
  found=None
  for m in re.finditer(r"(?<![A-Za-z0-9_])\d",item):
   tail=item[m.start():].strip()
   if not UNIT.match(" ".join(fold(tail).split())):continue
   # First actual duration token fixes the boundary. An invalid composite
   # duration cannot be silently reinterpreted as part of the preset name.
   seconds=duration(tail);label=item[:m.start()].strip(" :=") or tail
   found=(label,seconds);break
  if found is None:raise ValueError(HOLD)
  label,seconds=found;label=" ".join(label.split());key=normalized(label)
  if not LABEL.fullmatch(label) or key in seen or SPOKEN.search(key) or EXTRA.search(key):raise ValueError(HOLD)
  seen.add(key);out.append({"label":label,"seconds":seconds})
 if not 1<=len(out)<=8:raise ValueError(HOLD)
 return checked_presets(out)
def checked_presets(p):
 if not isinstance(p,list) or len(p)>8:raise ValueError(HOLD)
 seen=set()
 for row in p:
  if not isinstance(row,dict) or set(row)!={"label","seconds"} or not isinstance(row["label"],str) or not LABEL.fullmatch(row["label"]) or type(row["seconds"]) is not int or not 1<=row["seconds"]<=86400:raise ValueError(HOLD)
  key=normalized(row["label"])
  if key in seen or EXTRA.search(key) or SPOKEN.search(key) or common.safe_text(row["label"])!=row["label"]:raise ValueError(HOLD)
  seen.add(key)
 return adapter_checked(p)
def active(a):return isinstance(a,dict) and a.get("kind")==KIND and common.recognized_anchor({**a,"kind":common.KIND})
def plan(mode,presets=None):
 if mode not in ("create","create_build"):raise ValueError(HOLD)
 if presets is not None:checked_presets(presets)
 return {"kind":PLAN_KIND,"mode":mode,"presets":presets}
def valid_plan(a):
 try:return isinstance(a,dict) and a==plan(a["mode"],a["presets"])
 except (KeyError,ValueError,TypeError):return False
def new_goal(text):
 if not isinstance(text,str) or not text.strip() or len(text)>550:return None
 clean=text.strip().rstrip(" .!?");m=MARKER.search(clean)
 if m:head=clean[:m.start()].strip(" ,;:");raw=clean[m.end():].strip()
 elif ":" in clean:
  head,raw=clean.split(":",1);raw=raw.strip()
 else:head=clean;raw=None
 t=common.LEAD.sub("",normalized(head),count=1);modal=common.MODAL.match(t);b=t[modal.end():] if modal else t
 personal=bool(common.PERSON.match(b));b=common.PERSON.sub("",b,count=1);personal=personal or bool(re.match(rf"{common.MAKE} (?:mi|dla mnie)\b",b))
 p=PLATFORM.search(b)
 if p:b=" ".join((b[:p.start()]+b[p.end():]).split())
 h=HEAD.match(b)
 if not h or not (p or "apk " in h.group()):return None
 target=h.group();mode="create_build" if "apk " in target else "create";rest=b[h.end():].strip()
 if not any(k in target for k in ("minutnik","stoper","timer")) and not TIME_PURPOSE.match(rest):return None
 rest="" if rest in ("lokalnie","offline","bez internetu") else re.sub(r" (?:lokalnie|offline|bez internetu)$","",rest).strip()
 if "html" in b:return None
 rest=re.sub(r"(?:^| )(?:bez alarmu(?: w tle)?|bez powiadomien)$","",rest).strip()
 if common.safe_text(text)!=text or EXTRA.search(rest):return "hold",mode,None
 # Explicit bare duration in the head is allowed, without inventing a name.
 if raw is None and rest.startswith("na "):
  try:duration(rest[3:]);raw=rest[3:];rest=""
  except ValueError:return "hold",mode,None
 if rest and not PURPOSE.fullmatch(rest) or re.search(r"\b(?:i|oraz|lub|albo)\b",rest):return "hold",mode,None
 stopwatch_only="stoper" in target and "minutnik" not in target
 if raw is None or not raw:
  if not stopwatch_only:return "ask",mode,None
  return ("info" if modal and not personal else mode),mode,[]
 try:presets=parse_presets(raw)
 except ValueError:return "hold",mode,None
 return ("info" if modal and not personal else mode),mode,presets
def request(text,prior=None):
 fresh=new_goal(text)
 if fresh:return fresh
 if not isinstance(text,str) or not text.strip() or len(text)>550:return None
 shadow={"kind":common.KIND,"source_sha":"a"*64,"archive_sha":"b"*64,"build_state":"source_ready"}
 if active(prior):
  control=common.classify(text,shadow)
  if control=="hold":
   body=common.LEAD.sub("",normalized(text));modal=common.MODAL.match(body);body=body[modal.end():] if modal else body;body=common.PERSON.sub("",body,count=1)
   if common.APP_HEAD.match(body):return None
  if control in ("build","build_info","status","test","install_info","hold"):return control,"create",None
 if valid_plan(prior):
  control=common.classify(text,shadow);mode=prior["mode"];presets=prior["presets"]
  if control in ("build","build_info","status","test","install_info"):
   if presets is None:return "ask",mode,None
   if control=="build":return "create_build","create_build",presets
   if control=="status":return "create","create",presets
   return "info",mode,presets
  t=normalized(text)
  explicit=re.match(r"^(?:czasy|presety|ustawienia)\s*[:=]",t)
  if t in ("sam stoper","tylko stoper","bez minutnika") or explicit or (re.search(r"\d",t) and not SPOKEN.search(t)):
   try:return mode,mode,parse_presets(text)
   except ValueError:return "hold",mode,None
 return None
def display(p):return ", ".join(r["label"]+" ("+str(r["seconds"])+" s)" for r in p) if p else "sam stoper (bez presetów minutnika)"
def route(chat,text,prior):
 if active(prior) or valid_plan(prior):
  last=chat.db.execute("SELECT context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
  if last and last[0]:prior=None
 fresh=new_goal(text)
 if fresh is not None:prior=None
 req=fresh if fresh is not None else request(text,prior)
 if req is None:return None
 action,mode,p=req
 import native_timer069 as adapter
 safe=common.safe_text(text)
 if action in ("create","create_build"):return adapter.handle(chat,safe,action,presets=p)
 if action=="build":return adapter.handle(chat,safe,"build",prior=prior)
 if active(prior) and action in ("build_info","status"):return adapter.handle(chat,safe,"status",prior=prior)
 if active(prior) and action in ("test","install_info","hold"):
  raw=adapter.verified_archive(chat,prior);chat.add("user",safe)
  if not isinstance(raw,bytes):return chat.result(common.BAD_PRIOR)
  ready=prior["build_state"]=="apk_ready"
  answer=common.HOLD if action=="hold" else (common.APK_TEST if ready else common.SOURCE_TEST) if action=="test" else (common.APK_INSTALL if ready else common.SOURCE_INSTALL)
  return chat.result(answer,anchor=prior,model_archive=base64.b64encode(raw).decode("ascii"))
 chat.add("user",safe)
 if action=="info":return chat.result(INFO+" Czasy: "+display(p)+". Napisz „Przygotuj źródła” lub „Przygotuj APK”.",anchor=plan(mode,p))
 if action=="ask":return chat.result((PENDING+" " if valid_plan(prior) else "")+ASK,anchor=plan(mode))
 if action=="hold":return chat.result(HOLD,anchor=plan(mode))
 return chat.result(common.BAD_PRIOR)
