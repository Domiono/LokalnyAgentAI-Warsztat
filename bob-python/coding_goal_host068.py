"""Host adapter for existing natural programming/diagnosis routing.

No new command syntax. Common GoalContract envelope; private candidate is
ephemeral between bounded steps and never persisted as a generic draft.
"""
import contextlib,re
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import safe_path
import diagnosis,example_memory059 as memory,example_repair059
import coding_workflow068 as workflow
REPAIR=re.compile(r"\b(?:napraw\w*|popraw\w*|ogarnij|zaradz\w*|usun blad|zrob z tym porzadek)\b")
ANALYZE=re.compile(r"\b(?:sprawdz\w*|przeanalizuj\w*|zdiagnozuj\w*|znajdz przyczyn\w*)\b")
READ_ONLY=re.compile(r"\b(?:nie zmieniaj|niczego nie zmieniaj|bez zmian|tylko sprawdz|tylko diagnoz\w*|bez zapisu)\b")
EXTERNAL=re.compile(r"\b(?:github|internet|online|wyslij\w*|opublikuj\w*|uruchom\w*|usun\w*|skasuj\w*|zainstaluj\w*)\b|https?://")
NEGATED=re.compile(r"\b(?:bez internetu|lokalnie bez internetu|nie wysylaj\w*|nie uruchamiaj\w*|bez uruchamiania|bez wysylania)\b")
PAUSED="Zatrzymałem analizę lokalnego celu. Nie zapisałem pliku ani nie zachowałem częściowej propozycji."
def authority(goal,tool):
 if tool not in ("programming","diagnosis") or not isinstance(goal,str) or not 1<=len(goal)<=1000:return None
 if sensitive(goal) or scrub(goal)!=goal:return None
 t=fold(goal);clean=NEGATED.sub(" ",t)
 if EXTERNAL.search(clean.replace("usun blad","napraw")):return None
 repair=bool(REPAIR.search(t))
 if not repair and tool!="diagnosis" and not diagnosis.symptom(goal) and not ANALYZE.search(t):return None
 return repair and not READ_ONLY.search(t)
def has_evidence(chat,goal):
 """Read-only metadata check; no contents until plan preflight."""
 w=chat.s.w
 try:
  inv=w.list_inventory();files=[p for p in inv["files"] if p.lower().endswith((".py",".gd")) and workflow.numeric.safe(p)]
  if not files:return False
  if workflow.named(goal,"csv"):return True
  if any(p.endswith(".py") and diagnosis.is_test(p) for p in files):return True
  saved=memory.checked(example_repair059.stored(chat))
  if any(memory.key(chat.project_key(),p) in saved for p in files):return True
  for path in files:
   if diagnosis.is_test(path):continue
   for name in workflow.companion(path,files):
    try:safe_path(w.root,name,{".csv"});return True
    except FileNotFoundError:continue
    except (ValueError,OSError):return True # workflow will hold unsafe scope
  return False
 except (ValueError,OSError,TypeError,KeyError):return False
def request(chat,goal,tool,progress=None):
 allow=authority(goal,tool)
 if allow is None or chat.s.w.pending or chat.s.w.groups:return None
 import coding_group_goal068
 coordinated=coding_group_goal068.request(chat,goal,tool,progress)
 if coordinated is not None:return coordinated
 import payload_key_goal068
 payload=payload_key_goal068.request(chat,goal,tool,progress)
 if payload is not None:return payload
 if not has_evidence(chat,goal):return None
 import research_stop059
 window=getattr(research_stop059,"local_goal_window068",lambda:contextlib.nullcontext(lambda:False))
 before=set(chat.s.w.pending)
 try:
  with window() as stopped:
   plan=workflow.build_plan(chat,goal,allow)
   if progress:progress("Sprawdzam lokalne źródła i niezależne próby…")
   if stopped():return chat.result(PAUSED)
   fact,private=workflow.execute_step(chat,goal,plan,plan["steps"][0])
   if stopped():return chat.result(PAUSED)
   if not fact["evidence"].get("related_tests") and not fact["evidence"].get("scope_failed"):return None
   answer=fact["message"]
   if allow and fact["status"]=="verified":
    if progress:progress("Weryfikuję jedną propozycję przed przeglądem…")
    review,_=workflow.execute_step(chat,goal,plan,plan["steps"][1],private)
    if review["status"]!="awaiting_approval":answer=review["message"]
   if stopped():
    for k in set(chat.s.w.pending)-before:chat.s.w.pending.pop(k,None)
    return chat.result(PAUSED)
   # Do not use legacy patch anchor: generic DraftStore restores without specialized
   # independent proof markers. Keep reviewed coding proposal ephemeral.
   return chat.result(answer,anchor={"kind":"project_read","project":chat.project_key(),"coding_goal068":True,"plan_sha":plan["plan_sha"]})
 except (ValueError,OSError,RuntimeError,TypeError,KeyError):
  for k in set(chat.s.w.pending)-before:chat.s.w.pending.pop(k,None)
  return chat.result(workflow.HOLD)
