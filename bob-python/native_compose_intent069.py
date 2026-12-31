"""Natural composed native form: existing record schema + exact arithmetic binding.
No free model code. Missing pieces are requested separately; only complete specs create sources.
"""
import base64,re
from dataclasses import dataclass
import app_intent069 as common
import native_form_intent069 as form
import native_calc_intent069 as calc
import native_composed_form069 as adapter
from natural_chat import fold
KIND="native_composed_form069";PLAN_KIND="native_compose_plan069"
ASK_FIELDS="Jakie pola ma mieć ten formularz z obliczeniami? Podaj do 7 nazw, np. „Nazwa, Stawka, Dni (liczba)”. Wynik obliczany jest osobnym polem. Nie przygotowałem jeszcze źródeł."
ASK_FORMULA="Jak ma się nazywać wynik i jak go obliczać? Napisz np. „Kwota = stawka razy dni”. Mogę użyć tylko pól liczbowych z tego formularza. Nie przygotowałem jeszcze źródeł."
HOLD="Nie potwierdziłem bezpiecznego formularza z obliczeniami. Podaj do 7 różnych nazw pól i jeden nazwany wynik z prostym wzorem, np. „Nazwa, Stawka, Dni; Kwota = stawka razy dni”. Nie tworzę programu z dodatkowych poleceń ani prywatnych danych."
BIND="Nie potwierdziłem powiązania wzoru z istniejącymi polami liczbowymi. Podaj poprawny wzór albo popraw nazwy i typy pól; nie przygotowałem źródeł."
INFO="Mogę połączyć ten formularz i wzór w lokalną aplikację Android. Nie uruchomiłem tworzenia źródeł ani kompilacji."
PENDING="Nie powstały jeszcze potwierdzone źródła ani APK."
CUE=re.compile(r"\b(?:z obliczeniami|z (?:automatycznym )?obliczaniem(?: wyniku)?|z wyliczanym wynikiem|z obliczanym polem|z polem obliczanym)\b")
RESULT=re.compile(r"(?iu)(?:^|[,;]\s*|\s+(?:i|oraz)\s+)(obliczany wynik|obliczane pole|pole obliczane|wyliczany wynik|wynik obliczany|obliczaj|oblicz|wyliczaj|wylicz|wynik)\b\s*:?\s*")
EQUAL=re.compile(r"(?iu)\s*(?:=|:|\bjako\b|\bwedług wzoru\b|\bwedlug wzoru\b)\s*")
EXPR=re.compile(r"[a-z0-9_ .,()+*/-]+")
CALC_PURPOSE=re.compile(r"\bdo (?:obliczania|liczenia|wyliczania|przeliczania) [a-z0-9-]+(?: [a-z0-9-]+){0,5}$")
FORM_NOUN=re.compile(r"\b(?:formularz\w*|aplikacj\w*|apke|program)\b")
def norm(s):return " ".join(fold(s).split()).rstrip(" .!?")
def safe(s):return isinstance(s,str) and common.safe_text(s)==s and not any(ord(c)<32 for c in s)
def clean_fields(raw):
 s=raw.strip().rstrip(" .!?")
 while True:
  t=form.SUPPORTED_FIELDS_TAIL.sub("",s,count=1)
  if t==s:return s
  s=t.strip()
def fields_with_implicit(raw):
 clean=clean_fields(raw);marker=form.MARKER.match(clean)
 if marker:clean=clean[marker.end():].strip()
 vals=form.fields_parse(clean)
 if len(vals)>7 or any(re.search(r"\b(?:oblicz\w*|wylicz\w*)\b",fold(row["label"])) for row in vals):raise ValueError(HOLD)
 protected=re.sub(r"(?iu)\bimi[eę]\s+i\s+nazwisko\b",lambda m:m.group(0).replace(" ","\x01"),clean)
 parts=re.split(r"(?iu)\s*[,;]\s*|\s+(?:i|oraz)\s+",protected)
 if len(parts)!=len(vals):raise ValueError(HOLD)
 implicit=[]
 for part,row in zip(parts,vals):
  t=" ".join(part.replace("\x01"," ").strip().split())
  if not form.TYPE_SUFFIX.fullmatch(t) and not form.TYPE_PREFIX.fullmatch(t):implicit.append(row["label"])
 return vals,implicit
def result_label(s):
 if not isinstance(s,str):raise ValueError(HOLD)
 label=" ".join(s.strip().split())
 if not form.LABEL_RE.fullmatch(label) or form.fields_parse(label+" (liczba)")!=[{"label":label,"type":"liczba"}]:raise ValueError(HOLD)
 return label
def raw_formula(s):
 if not safe(s) or not 1<=len(s)<=220:raise ValueError(HOLD)
 t=norm(s)
 if not EXPR.fullmatch(t) or calc.EXTRA.search(t) or calc.SPOKEN.search(t) or not calc.MATH.search(t):raise ValueError(HOLD)
 return t
def expression(s,default=None):
 m=EQUAL.search(s)
 if m is None:raise ValueError(HOLD)
 label=s[:m.start()].strip() or default
 if label is None:raise ValueError(HOLD)
 return result_label(label),raw_formula(s[m.end():])
def result_prefix(marker,tail):
 m=EQUAL.search(tail)
 if m is None:return False
 label=" ".join(tail[:m.start()].strip().split())
 return bool(form.LABEL_RE.fullmatch(label) or not label and fold(marker).startswith("wynik"))
def has_expression(raw):
 return bool(raw and any(result_prefix(m[1],raw[m.end():]) for m in RESULT.finditer(raw)))
def split_details(raw,allow_direct=True):
 # Each result clause must have an explicit label/expression separator.
 clean=clean_fields(raw)
 for m in RESULT.finditer(clean):
  tail=clean[m.end():]
  if result_prefix(m[1],tail):
   label,formula=expression(tail,"Wynik" if fold(m[1]).startswith("wynik") else None)
   return clean[:m.start()].strip(" ,;"),label,formula
 if allow_direct and "=" in clean:
  head,sep,last=clean.rpartition(";")
  label,formula=expression(last if sep else clean)
  return head.strip(" ,;") if sep else "",label,formula
 return clean,None,None
def checked_fields(fields,implicit):
 if fields is None:
  if implicit:raise ValueError(HOLD)
  return
 if not isinstance(fields,list) or not 1<=len(fields)<=7 or form.fields_parse(form.typed_body(fields))!=fields:raise ValueError(HOLD)
 if not isinstance(implicit,list) or any(type(x) is not str for x in implicit) or len(set(implicit))!=len(implicit) or not set(implicit)<={f["label"] for f in fields}:raise ValueError(HOLD)
def spec_for(fields,implicit,result,formula):
 checked_fields(fields,implicit)
 if fields is None or result is None or formula is None:raise ValueError(BIND)
 raw=raw_formula(formula);by={}
 for row in fields:
  label=fold(row["label"]);key=label.replace(" ","_")
  if key in by:raise ValueError(BIND)
  by[key]=row
  if "-" in label and re.search(r"(?<![a-z0-9_])"+re.escape(label)+r"(?![a-z0-9_])",raw):raise ValueError(BIND)
 # Exact multi-word label phrases are transformed longest first; no guessed
 # synonyms or arbitrary variable mapping, and explicit typed fields retained.
 for label in sorted((fold(f["label"]) for f in fields if " " in f["label"]),key=lambda x:(-len(x),x)):
  raw=re.sub(r"(?<![a-z0-9_])"+re.escape(label)+r"(?![a-z0-9_])",label.replace(" ","_"),raw)
 mapped=calc.formula_text(raw)
 from native_calc069 import parse_formula
 names=parse_formula(mapped)["names"]
 adjusted=[]
 for f in fields:
  kind=f["type"];key=fold(f["label"]).replace(" ","_")
  if kind=="tekst" and f["label"] in implicit and key in names:kind="liczba"
  adjusted.append({"label":f["label"],"type":kind})
 return adapter.make_spec(adjusted,result,mapped)
@dataclass
class Action:
 kind:str
 mode:str="create"
 fields:list|None=None
 implicit:list|None=None
 result:str|None=None
 formula:str|None=None
 info:bool=False
 spec:dict|None=None
def resolve(mode,fields,implicit,result,formula,info=False):
 if fields is None:return Action("ask_fields",mode,None,[],result,formula,info)
 if result is None or formula is None:return Action("ask_formula",mode,fields,implicit,None,None,info)
 try:spec=spec_for(fields,implicit,result,formula)
 except (ValueError,TypeError,KeyError):return Action("hold_bind",mode,fields,implicit,result,formula,info)
 return Action("info" if info else mode,mode,fields,implicit,result,formula,info,spec)
def active(a):return isinstance(a,dict) and a.get("kind")==KIND and common.recognized_anchor({**a,"kind":common.KIND})
def plan(mode,fields=None,implicit=None,result=None,formula=None,info=False):
 if mode not in ("create","create_build") or type(info) is not bool:raise ValueError(HOLD)
 implicit=[] if implicit is None else implicit;checked_fields(fields,implicit)
 if (result is None)!=(formula is None) or result is not None and (result_label(result)!=result or raw_formula(formula)!=formula):raise ValueError(HOLD)
 return {"kind":PLAN_KIND,"mode":mode,"fields":fields,"implicit":implicit,"result":result,"formula":formula,"info":info}
def valid_plan(a):
 try:return isinstance(a,dict) and a==plan(a["mode"],a["fields"],a["implicit"],a["result"],a["formula"],a["info"])
 except (ValueError,TypeError,KeyError):return False
def composed_head(simple,tail):
 parsed=form.head_form(simple,tail)
 if parsed is not None:return parsed
 # Explicit form-to-calculate purpose is not a request to invent a formula.
 platform=form.PLATFORM.search(simple);base=" ".join(form.PLATFORM.sub("",simple,count=1).split())
 m=CALC_PURPOSE.search(base)
 if m and not form.EXTRA.search(base) and not re.search(r"\b(?:i|oraz)\b",m.group()):
  return form.head_form(base[:m.start()].strip(),tail or bool(platform))
 return None
def new_goal(text):
 if not isinstance(text,str) or not text.strip() or len(text)>650:return None
 clean=text.strip().rstrip(" .!?");marker=form.MARKER.search(clean);raw=None;head=clean
 if marker:head=clean[:marker.start()].strip(" ,;:");raw=clean[marker.end():].strip()
 elif ":" in clean:head,raw=clean.split(":",1);raw=raw.strip()
 # Result expression can itself follow the head directly.
 if raw is None:
  m=RESULT.search(clean)
  if m and result_prefix(m[1],clean[m.end():]):head=clean[:m.start()].strip(" ,;:");raw=clean[m.start():].strip(" ,;")
 tail=False
 if raw is not None:
  pm=form.PLATFORM_ORIG.search(raw)
  if pm and not raw[pm.end():].strip(" .!?"):tail=True;raw=raw[:pm.start()].strip(" ,;")
 folded=norm(head);cue=CUE.search(folded) or re.search(r"\bformularz\w*\b",folded) and CALC_PURPOSE.search(" ".join(form.PLATFORM.sub("",folded,count=1).split()))
 has=has_expression(raw)
 direct_expression=bool(raw and "=" in raw and ";" in raw)
 if not (cue or has or direct_expression):return None
 if not FORM_NOUN.search(folded) or re.search(r"\b(?:html|docx|pdf)\b",folded):return None
 simple=CUE.sub(" ",folded);parsed=composed_head(simple,tail)
 # An app with explicitly listed input fields and named calculation is a
 # form goal even if user hasn't used the word formularz.
 if parsed is None and (marker is not None or raw and ";" in raw) and (has or direct_expression):
  generic=re.sub(r"\b(?:aplikacje|apke|program)\b","formularz",simple,count=1)
  parsed=composed_head(generic,tail)
 if not parsed:
  # Only an explicit creation on Android (or APK) owns an unsafe new goal.
  b=common.LEAD.sub("",simple,count=1);m=common.MODAL.match(b);b=b[m.end():] if m else b;b=common.PERSON.sub("",b,count=1)
  if form.MAKE.match(b) and (tail or form.PLATFORM.search(b) or "apk formularza" in b):return Action("hold")
  return None
 mode,info=parsed
 if not safe(text):return Action("hold",mode)
 try:
  f,r,v=split_details(raw or "")
  fields,implicit=fields_with_implicit(f) if f else (None,[])
  return resolve(mode,fields,implicit,r,v,info)
 except ValueError:return Action("hold",mode)
def request(text,prior=None):
 fresh=new_goal(text)
 if fresh:return fresh
 if not isinstance(text,str) or not text.strip() or len(text)>650:return None
 shadow=form.SHADOW
 if active(prior) or valid_plan(prior):
  import native_timer_intent069 as timer
  if timer.new_goal(text) is not None or calc.new_goal(text) is not None or form.new_goal(text) is not None:return None
 if active(prior):
  control=common.classify(text,shadow)
  if control=="hold":
   body=common.LEAD.sub("",norm(text),count=1);m=common.MODAL.match(body);body=body[m.end():] if m else body;body=common.PERSON.sub("",body,count=1)
   if common.APP_HEAD.match(body):return None
  if control in ("build","build_info","status","test","install_info","hold"):return Action(control)
 if valid_plan(prior):
  control=common.classify(text,shadow);mode=prior["mode"];f=prior["fields"];implicit=prior["implicit"];r=prior["result"];v=prior["formula"];info=prior["info"]
  if control in ("build","build_info","status","test","install_info"):
   body=common.LEAD.sub("",norm(text),count=1);modal=common.MODAL.match(body)
   pure_status=control=="status" and bool(modal) and not common.PERSON.match(body[modal.end():]) and not re.match(rf"{common.MAKE} (?:mi|dla mnie)\b",body[modal.end():])
   return resolve("create_build" if control=="build" else "create" if control=="status" and not pure_status else mode,f,implicit,r,v,control not in ("build","status") or pure_status)
  t=text.strip().rstrip(" .!?")
  # Explicit field markers, named expression or structured list only.
  if not (form.MARKER.match(t) or form.TYPE_SUFFIX.fullmatch(t) or form.TYPE_PREFIX.fullmatch(t) or "=" in t or has_expression(t) or not form.SPOKEN.search(norm(t)) and re.search(r"[,;]|\b(?:i|oraz)\b",norm(t))):return None
  if not safe(text):return Action("hold",mode)
  try:
   fields,new_r,new_v=split_details(t)
   if fields:f,implicit=fields_with_implicit(fields)
   if new_r is not None:r,v=new_r,new_v
   return resolve(mode,f,implicit,r,v,info)
  except ValueError:return Action("hold",mode)
 return None
def route(chat,text,prior):
 if active(prior) or valid_plan(prior):
  last=chat.db.execute("SELECT context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
  if last and last[0]:prior=None
 fresh=new_goal(text)
 if fresh is not None:prior=None
 req=fresh if fresh is not None else request(text,prior)
 if req is None:return None
 action=req.kind;safe_text=common.safe_text(text)
 if action in ("create","create_build"):return adapter.handle(chat,safe_text,action,spec=req.spec)
 if action=="build":return adapter.handle(chat,safe_text,"build",prior=prior)
 if active(prior) and action in ("build_info","status"):return adapter.handle(chat,safe_text,"status",prior=prior)
 if active(prior) and action in ("test","install_info","hold"):
  raw=adapter.verified_archive(chat,prior);chat.add("user",safe_text)
  if not isinstance(raw,bytes):return chat.result(common.BAD_PRIOR)
  ready=prior["build_state"]=="apk_ready"
  answer=common.HOLD if action=="hold" else (common.APK_TEST if ready else common.SOURCE_TEST) if action=="test" else (common.APK_INSTALL if ready else common.SOURCE_INSTALL)
  return chat.result(answer,anchor=prior,model_archive=base64.b64encode(raw).decode("ascii"))
 chat.add("user",safe_text)
 anchor=plan(req.mode,req.fields,req.implicit,req.result,req.formula,req.info)
 if action=="info":return chat.result(INFO+" Pola: "+form.display(req.spec["fields"])+". Wynik: "+req.spec["result"]+" = "+req.spec["calc"]["formula"]+". Napisz „Przygotuj źródła” lub „Przygotuj APK”.",anchor=anchor)
 if action=="ask_fields":return chat.result(ASK_FIELDS,anchor=anchor)
 if action=="ask_formula":return chat.result(ASK_FORMULA+" Pola: "+form.display(req.fields)+".",anchor=anchor)
 if action=="hold_bind":return chat.result(BIND+" Pola: "+form.display(req.fields)+".",anchor=anchor)
 if action=="hold":return chat.result(HOLD,anchor=anchor)
 return chat.result(common.BAD_PRIOR)
