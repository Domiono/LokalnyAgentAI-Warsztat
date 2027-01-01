"""Local cross-device transfer of the trusted fixed DOCX viewer source.

No arbitrary imported code: compare exact ZIP bytes to bundled audited source.
GitHub is an optional read-only registration check only. No dispatch, upload,
branch creation or use of the creative-workshop recovery journal here.
"""
import base64,hashlib,re
from natural_chat import fold
from app_intent069 import recognized_anchor,safe_text
import docx_program069 as doc
KIND="docx_transfer069";REPO="domiono/lokalnyagentai-warsztat";REF="bob/pracus-0.69"
WORKFLOW=".github/workflows/bob-docx-workshop069.yml";WORKFLOW_NAME="Bob 0.69 offline DOCX viewer build workshop"
WORKFLOW_SHA="b5d97ca06d5587f7dbd56d40dd6be94449d9e586bf69e50a09f4ba63deed33ea"
SOURCE_LIMIT=65536
TOP="Zapisz ZIP źródeł i skopiuj go przez kabel na komputer. W Bob AI na Windows napisz: „Wczytaj ZIP czytnika DOCX z telefonu i przygotuj APK”, a następnie wybierz ten ZIP. Jeśli komputer ma skonfigurowane Android SDK i JDK, Bob spróbuje zbudować APK lokalnie. Gdy pojawi się „Pobierz APK czytnika”, pobierz plik i skopiuj go na telefon. Tam sam zdecydujesz, czy otworzyć plik w instalatorze systemu. Niczego nie przesyłam do internetu ani nie instaluję."
MISSING="Najpierw przygotuj źródła czytnika DOCX w rozmowie. Nie ma jeszcze potwierdzonego ZIP do przeniesienia."
PICK="Wybierz zapisany ZIP czytnika DOCX z telefonu. Sprawdzę dokładne bajty ze wzorcem Boba, nie uruchomię żadnego obcego projektu ani pliku DOCX."
WRONG="Nie potwierdziłem identycznych źródeł czytnika. Wybierz oryginalny ZIP zapisany z Boba; nie uruchomiłem plików ani kompilacji."
LOADED="Wczytałem i potwierdziłem identyczny ZIP źródeł czytnika DOCX z telefonu. Projekt źródłowy jest gotowy. Napisz „Przygotuj APK”, aby spróbować lokalnej kompilacji SDK/JDK. Nie instalowałem aplikacji."
NO_REPO="Nie mam potwierdzonego dostępu do dedykowanego publicznego warsztatu Domiono/LokalnyAgentAI-Warsztat. Nie uruchamiam obcego workflow ani nie wysyłam źródeł."
NOT_REGISTERED="Nie potwierdziłem zarejestrowanego, aktywnego workflow czytnika na domyślnej gałęzi repozytorium GitHub. Nie uruchamiam kompilacji z gałęzi, która może nie być dostępna przez workflow_dispatch."
UNVERIFIED="Nie potwierdziłem dokładnego workflow lub wskazanej gałęzi. Nie uruchamiam kompilacji i nie ponawiam zlecenia."
READY_HOLD="GitHub potwierdził publiczne repozytorium oraz zgodny, aktywny workflow na domyślnej i wskazanej gałęzi. To kontrola dostępności, nie zatwierdzony niezmienny cel kompilacji. Nie uruchomiłem zadania Actions ani nie wysłałem żadnego dokumentu."
# Do not match asking to read a DOCX document itself. Require explicit viewer
# source ZIP/project and phone/PC transfer or existing verified viewer context.
LEAD=re.compile(r"^(?:(?:bob|a|ale|to|teraz|prosze|no to)[ ,]+){0,4}")
IMPORT=re.compile(r"(?:wczytaj|wczytac|importuj|zaimportuj|zaladuj|otworz|przyjmij) (?:mi )?(?:(?:zip|plik zip|zrodla|projekt zrodlowy|projekt) (?:czytnika (?:plikow )?docx|aplikacji czytnika docx)(?: z telefonu| z androida| z poprzedniego telefonu)?|(?:zip|plik zip|zrodla) z telefonu(?: czytnika docx)?)(?: (?:i|a potem) (?:zbuduj|przygotuj|skompiluj) (?:mi )?(?:plik )?apk)?")
BUILD_SUFFIX=re.compile(r"(?: i| a potem) (?:zbuduj|przygotuj|skompiluj) (?:mi )?(?:plik )?apk$")
TRANSFER=re.compile(r"(?:(?:jak |czy )?(?:moge |mam |mozesz mi |mozesz |dac rade )?)?(?:przenies|przeniesc|przeniose|przeniesiesz|przekaz|przekazac|skopiuj|skopiowac|przekopiuje) (?:ten program|te aplikacje|ta aplikacje|projekt|zrodla|zip|czytnik docx|program|to) (?:na komputer|na windows|do windowsa|na pc|do komputera)(?: lokalnie)?")
REMOTE=re.compile(r"(?:(?:czy |jak |sprawdz czy )?(?:mozesz |mozna |dasz rade |potrafisz )?)?(?:zbuduj|zbudowac|przygotuj|przygotowac|skompiluj|skompilowac|sprawdz) (?:mi )?(?:(?:plik )?apk|czytnik docx)(?: (?:tego programu|tej aplikacji))? (?:przez githuba?|w githubie|w warsztacie(?: github)?|za pomoca githuba?)")
REMOTE_CHECK=re.compile(r"(?:sprawdz|czy) (?:czy )?(?:warsztat(?: github)?|github) (?:moze zbudowac|moze przygotowac|zbuduje|przygotuje|jest gotowy do zbudowania) (?:apk|czytnik docx)")
NO_RUN="Nie ma potwierdzonego zlecenia kompilacji APK tego czytnika w warsztacie. Nie pobieram przypadkowych artefaktów i nie ponawiam zadania."
MIXED="Nie wykonuję mieszanego polecenia: wybierz lokalny transfer albo sprawdzenie warsztatu bez wysyłania, instalacji, publikacji i innych działań. Niczego nie uruchomiłem."
REMOTE_APPROVE=re.compile(r"(?:zatwierdzam|zatwierdz|potwierdzam|uruchom) (?:(?:(?:zbudowanie|kompilacje|przygotowanie) )?apk (?:przez githuba?|w githubie|w warsztacie(?: github)?)|warsztat apk)")
REMOTE_STATUS=re.compile(r"(?:sprawdz|pokaz|pobierz) (?:wynik|status|gotowy apk|apk) (?:(?:kompilacji apk |kompilacji czytnika docx |apk )?(?:z warsztatu(?: github)?|w warsztacie(?: github)?|z githuba?|w githubie))")
CLAUSE=re.compile(r"[,;]|\b(?:i|oraz|potem|nastepnie)\b")
SRC_INFO="Na tym telefonie mogę przygotować i zapisać źródła. Import do kompilacji wykonaj w Bobie na Windows. "+TOP
def request(text,prior=None):
 if not isinstance(text,str) or not text.strip() or len(text)>300:return None
 t=LEAD.sub(""," ".join(fold(text).split()).rstrip(" .!?"),count=1)
 if IMPORT.fullmatch(t) and ("docx" in t or recognized_anchor(prior) or valid_plan(prior)):return "import_build" if BUILD_SUFFIX.search(t) else "import"
 if TRANSFER.fullmatch(t) and ("docx" in t or recognized_anchor(prior)):return "transfer" if recognized_anchor(prior) else "missing"
 if (REMOTE.fullmatch(t) or REMOTE_CHECK.fullmatch(t) or REMOTE_APPROVE.fullmatch(t)) and ("docx" in t or recognized_anchor(prior)):return "remote" if recognized_anchor(prior) else "missing"
 if REMOTE_STATUS.fullmatch(t) and ("docx" in t or recognized_anchor(prior)):return "no_run"
 # Preflight a complete safe prefix, hold every unrecognized extra clause.
 # The exact import-and-build grammar above remains a permitted local plan.
 if "docx" in t or recognized_anchor(prior):
  for part in CLAUSE.finditer(t):
   prefix=t[:part.start()].strip()
   if any(p.fullmatch(prefix) for p in (IMPORT,TRANSFER,REMOTE,REMOTE_CHECK,REMOTE_APPROVE,REMOTE_STATUS)):return "hold"
 return None
def plan(mode):
 if mode not in ("import","import_build"):raise ValueError("Nieprawidłowy import.")
 return {"kind":KIND,"mode":mode,"source_sha":doc.SOURCE_SHA}
def valid_plan(a):
 return isinstance(a,dict) and set(a)=={"kind","mode","source_sha"} and a.get("mode") in ("import","import_build") and a==plan(a["mode"])
def latest_import(chat):
 row=chat.db.execute("SELECT id,role,context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
 a=chat.last_anchor()
 return (row[0],a) if row and row[1]=="assistant" and not row[2] and valid_plan(a) else None
def file_bytes(data):
 if not isinstance(data,str) or not 1<=len(data)<=((SOURCE_LIMIT+2)//3)*4:raise ValueError(WRONG)
 try:raw=base64.b64decode(data,validate=True)
 except (ValueError,TypeError):raise ValueError(WRONG)
 if raw!=doc.source_archive() or len(raw)>SOURCE_LIMIT:raise ValueError(WRONG)
 return raw
def import_choice(chat,data):
 # Compare both current chat epoch and latest exact picker anchor. No stale
 # browser, invalid input or reset may start compiling.
 if not isinstance(data,dict) or set(data)!={"id","data","turn_epoch068"} or type(data["id"]) is not int or type(data["turn_epoch068"]) is not int or data["turn_epoch068"]!=chat.browser_epoch068:raise ValueError("Rozmowa się zmieniła. Poproś o wczytanie ZIP ponownie.")
 current=latest_import(chat)
 if current is None or current[0]!=data["id"]:raise ValueError("Nie ma aktualnego wyboru źródeł czytnika.")
 a=current[1]
 try:raw=file_bytes(data["data"])
 except ValueError:
  chat.add("user","Wybrano plik ZIP do sprawdzenia.")
  return chat.result(WRONG,anchor=a)
 if a["mode"]=="import_build":
  # Exact imported bytes equal the bundled input used by the existing build
  # adapter. The user had explicitly requested build before choosing the file.
  return doc.handle(chat,"Wybrano identyczne źródła z telefonu i zlecono lokalne przygotowanie APK.","create_build")
 chat.add("user","Wybrano identyczne źródła czytnika z telefonu.")
 return chat.result(LOADED,anchor=doc.anchor(raw,"source_ready"),model_archive=base64.b64encode(raw).decode("ascii"))

def _workflow_at(session,commit):
 if not isinstance(commit,str) or not re.fullmatch(r"[a-f0-9]{40}",commit):return False
 o=session._get("/contents/"+WORKFLOW+"?ref="+commit)
 if not isinstance(o,dict) or o.get("type")!="file" or o.get("path")!=WORKFLOW or o.get("encoding")!="base64" or type(o.get("size")) is not int or not 1<=o["size"]<=SOURCE_LIMIT or not isinstance(o.get("content"),str) or len(o["content"])>2*SOURCE_LIMIT:return False
 raw=base64.b64decode("".join(o["content"].split()),validate=True)
 return len(raw)==o["size"] and hashlib.sha256(raw).hexdigest()==WORKFLOW_SHA
def readiness(session):
 # Only the existing selected exact public repo. Do not initialize a new
 # session, widen access, upload sources, auto dispatch or infer registration.
 if session is None or getattr(session,"key",None)!=REPO or getattr(session,"private",None) is not False:return NO_REPO
 try:
  meta=session._get("")
  if not isinstance(meta,dict) or str(meta.get("full_name","")).lower()!=REPO or meta.get("private") is not False or meta.get("visibility")!="public" or meta.get("archived") is not False or meta.get("disabled") is not False:return NO_REPO
  default=meta.get("default_branch")
  if not isinstance(default,str) or not default or default!=session.base:return UNVERIFIED
  try:w=session._get("/actions/workflows/bob-docx-workshop069.yml")
  except Exception:return NOT_REGISTERED
  if not isinstance(w,dict) or w.get("path")!=WORKFLOW or w.get("name")!=WORKFLOW_NAME or w.get("state")!="active" or not re.fullmatch(r"[1-9][0-9]{0,20}",str(w.get("id",""))):return NOT_REGISTERED
  if not _workflow_at(session,session.head(default)):return NOT_REGISTERED
  if not _workflow_at(session,session.head(REF)):return UNVERIFIED
  return READY_HOLD
 except (ValueError,TypeError,OSError,KeyError,AttributeError):return UNVERIFIED
 except Exception:return UNVERIFIED
def route(chat,text,prior):
 command=request(text,prior)
 if command is None:return None
 if recognized_anchor(prior):
  last=chat.db.execute("SELECT context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
  if last and last[0]:prior=None;command=request(text,None)
  if command is None:return None
 if command in ("import","import_build"):
  chat.add("user",safe_text(text));return chat.result(PICK+(" Po identycznym ZIP spróbuję zbudować APK lokalnie." if command=="import_build" else ""),anchor=plan(command))
 raw=None
 if recognized_anchor(prior):raw=doc.verified_archive(chat,prior)
 chat.add("user",safe_text(text))
 if not isinstance(raw,bytes):return chat.result(MIXED if command=="hold" else NO_RUN if command=="no_run" else MISSING)
 if prior["build_state"]=="apk_ready":
  return chat.result("APK jest już w zachowanym, potwierdzonym wyniku. Pobierz APK z rozmowy; nie kompiluję go ponownie.",anchor=prior,model_archive=base64.b64encode(raw).decode("ascii"))
 message=MIXED if command=="hold" else NO_RUN if command=="no_run" else TOP if command=="transfer" else readiness(chat.s.repo)+" "+TOP
 return chat.result(message,anchor=prior,model_archive=base64.b64encode(raw).decode("ascii"))
