"""Natural native calculator goal; no HTML, model execution or inferred formula."""
import re,base64
import app_intent069 as common
from native_calc069 import parse_formula
from natural_chat import fold
KIND="native_calc069";PLAN_KIND="native_calc_plan069"
ASK="Jaki wzór ma obliczać ten kalkulator? Podaj go zwykłymi słowami, np. „cena razy dni” lub „(przychod minus koszt) przez dni”. Nazwy we wzorze będą polami liczbowymi. Nie przygotowałem jeszcze źródeł."
HOLD="Nie potwierdziłem jednego bezpiecznego wzoru. Podaj tylko wzór z 1–6 nazwami pól, prostymi liczbami i działaniami +, -, *, / lub słowami plus, minus, razy, przez. Nie tworzę programu z dodatkowych poleceń ani prywatnych danych."
INFO="Mogę przygotować lokalny kalkulator z tym wzorem. Nie uruchomiłem tworzenia źródeł ani kompilacji."
PENDING="Nie powstały jeszcze potwierdzone źródła ani APK."
HEAD=re.compile(rf"^{common.MAKE} (?:mi |dla mnie )?(?:prosty |lokalny |mobilny )?(?:kalkulator|apk kalkulatora|plik apk kalkulatora|aplikacje kalkulator|aplikacje|program|apke)(?= |$)")
PLATFORM=re.compile(r"\b(?:na androida|na androidzie|dla androida|pod androida|na android|na telefon z androidem|na smartfon z androidem|na urzadzenie z androidem|na telefon)\b")
MARKER=re.compile(r"(?iu)\s+(?:ze wzorem|z wzorem|według wzoru|wedlug wzoru|wzór|wzor|formuła|formula)\s*[:=]?\s*")
CALC_PURPOSE=re.compile(r"^do (?:liczenia|obliczania|wyliczania|przeliczania|obliczen)\b")
PURPOSE=re.compile(r"(?:do (?:liczenia|obliczania|wyliczania|przeliczania|obliczen|obliczeń) [a-z0-9 -]{1,70}|[a-z0-9_-]+(?: [a-z0-9_-]+){0,4})")
EXTRA=re.compile(r"\b(?:wyslij\w*|przeslij\w*|udostepnij\w*|opublikuj\w*|github\w*|nadpisz\w*|usun\w*|skasuj\w*|zainstal\w*|wgraj\w*|uruchom\w*|wykonaj\w*|pobierz\w*|zapisz\w*|wczytaj\w*|otworz\w*|zbuduj\w*|skompiluj\w*|potem|nastepnie|haslo\w*|pesel\w*|password\w*|token\w*|secret\w*|credential\w*|i|oraz)\b")
SPOKEN=re.compile(r"\b(?:co|jak|czy|dlaczego|hej|ok|tak|nie|teraz|prosze|dziekuje|czesc|chce|mozesz|potrafisz|napisz|powiedz|zrob|sprawdz|przygotuj|licz|oblicz)\b")
MATH=re.compile(r"[+*/-]|\b(?:plus|minus|razy|przez)\b")
LABEL_RE=re.compile(r"[a-z][a-z0-9_]{0,23}")
def normalized(s):return " ".join(fold(s).split()).rstrip(" .!?")
def formula_text(s):
 if not isinstance(s,str) or len(s)>220 or not s.strip() or any(ord(c)<32 for c in s):raise ValueError(HOLD)
 if common.safe_text(s)!=s:raise ValueError(HOLD)
 t=normalized(s);t=re.sub(r"^(?:wzor|formula|wynik)\s*(?:[:=]|to\b)\s*","",t,count=1)
 if EXTRA.search(t) or SPOKEN.search(t) or ";" in t:raise ValueError(HOLD)
 names=parse_formula(t)["names"]
 if any(not LABEL_RE.fullmatch(n) for n in names):raise ValueError(HOLD)
 return t
def active(a):
 return isinstance(a,dict) and a.get("kind")==KIND and common.recognized_anchor({**a,"kind":common.KIND})
def plan(mode,formula=None):
 if mode not in ("create","create_build") or formula is not None and formula_text(formula)!=formula:raise ValueError(HOLD)
 return {"kind":PLAN_KIND,"mode":mode,"formula":formula}
def valid_plan(a):
 try:return isinstance(a,dict) and a==plan(a["mode"],a["formula"])
 except (KeyError,ValueError,TypeError):return False
def new_goal(text):
 if not isinstance(text,str) or not text.strip() or len(text)>500:return None
 clean=text.strip().rstrip(" .!?");m=MARKER.search(clean)
 if m:head=clean[:m.start()].strip(" ,;:");raw=clean[m.end():].strip()
 elif ":" in clean:head,raw=clean.split(":",1);raw=raw.strip()
 else:head=clean;raw=None
 t=common.LEAD.sub("",normalized(head),count=1);modal=common.MODAL.match(t);b=t[modal.end():] if modal else t
 personal=bool(common.PERSON.match(b));b=common.PERSON.sub("",b,count=1);personal=personal or bool(re.match(rf"{common.MAKE} (?:mi|dla mnie)\b",b))
 p=PLATFORM.search(b)
 if p:b=(b[:p.start()]+b[p.end():]).strip();b=" ".join(b.split())
 h=HEAD.match(b)
 if not h or not (p or "apk kalkulatora" in h.group()):return None
 mode="create_build" if "apk kalkulatora" in h.group() else "create"
 rest=b[h.end():].strip()
 if not "kalkulator" in h.group() and not CALC_PURPOSE.match(rest):return None
 rest=re.sub(r" (?:lokalnie|offline|bez internetu)$","",rest).strip() if rest not in ("lokalnie","offline","bez internetu") else ""
 if "html" in b:return None
 if common.safe_text(text)!=text or EXTRA.search(rest) or rest and not PURPOSE.fullmatch(rest):return "hold",mode,None
 if raw is None or not raw:return "ask",mode,None
 try:f=formula_text(raw)
 except ValueError:return "hold",mode,None
 return ("info" if modal and not personal else mode),mode,f
def request(text,prior=None):
 fresh=new_goal(text)
 if fresh:return fresh
 if not isinstance(text,str) or not text.strip() or len(text)>500:return None
 shadow={"kind":common.KIND,"source_sha":"a"*64,"archive_sha":"b"*64,"build_state":"source_ready"}
 if active(prior):
  control=common.classify(text,shadow)
  if control=="hold" and common.APP_HEAD.match(common.LEAD.sub("",normalized(text))):return None
  if control in ("build","build_info","status","test","install_info","hold"):return control,"create",None
 if valid_plan(prior):
  control=common.classify(text,shadow);mode=prior["mode"];f=prior["formula"]
  if control in ("build","build_info","status","test","install_info"):
   if f is None:return "ask",mode,None
   if control=="build":return "create_build","create_build",f
   if control=="status":return "create","create",f
   return "info",mode,f
  t=normalized(text)
  explicit=re.match(r"^(?:wzor|formula|wynik)\s*(?:[:=]|to\b)",t)
  if explicit or MATH.search(t) and not SPOKEN.search(t):
   try:return mode,mode,formula_text(text)
   except ValueError:return "hold",mode,None
 return None
def route(chat,text,prior):
 if active(prior) or valid_plan(prior):
  last=chat.db.execute("SELECT context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
  if last and last[0]:prior=None
 fresh=new_goal(text)
 if fresh is not None:prior=None
 req=fresh if fresh is not None else request(text,prior)
 if req is None:return None
 action,mode,f=req
 import native_calc069 as adapter
 safe=common.safe_text(text)
 if action in ("create","create_build"):return adapter.handle(chat,safe,action,formula=f)
 if action=="build":return adapter.handle(chat,safe,"build",prior=prior)
 if active(prior) and action in ("build_info","status"):return adapter.handle(chat,safe,"status",prior=prior)
 if active(prior) and action in ("test","install_info","hold"):
  raw=adapter.verified_archive(chat,prior);chat.add("user",safe)
  if not isinstance(raw,bytes):return chat.result(common.BAD_PRIOR)
  ready=prior["build_state"]=="apk_ready"
  answer=common.HOLD if action=="hold" else (common.APK_TEST if ready else common.SOURCE_TEST) if action=="test" else (common.APK_INSTALL if ready else common.SOURCE_INSTALL)
  return chat.result(answer,anchor=prior,model_archive=base64.b64encode(raw).decode("ascii"))
 chat.add("user",safe)
 if action=="info":return chat.result(INFO+" Wzór: "+f+". Napisz „Przygotuj źródła” lub „Przygotuj APK”.",anchor=plan(mode,f))
 if action=="ask":return chat.result((PENDING+" " if valid_plan(prior) else "")+ASK,anchor=plan(mode))
 if action=="hold":return chat.result(HOLD,anchor=plan(mode))
 return chat.result(common.BAD_PRIOR)
