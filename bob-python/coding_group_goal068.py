"""One reviewed coordinated pair of local pure-helper repairs.
The unchanged caller's independent tests must fail with either isolated repair
and pass with both. No Python imports or execution, no model authority.
"""
from pathlib import PurePosixPath
import diagnosis,coding_workflow068 as wflow,helper_composition066 as composer
import example_repair059 as numeric,example_memory059 as memory,negative_lesson065 as negative
from project_audit052 import read_bytes,safe_label
from function_probe059 import safe
from coding_goal_host068 import authority
from contextlib import nullcontext
STALE="Projekt, dowody lub testy całej pary zmieniły się podczas kontroli. Ponów diagnozę."
HOLD="Nie potwierdziłem bezpiecznego wspólnego rozwiązania w obu plikach. Nie przygotowałem częściowej poprawki."
STOP="Zatrzymałem sprawdzanie wspólnej naprawy. Nie zapisałem plików."
def facts(chat):
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory()
 if inv["truncated"]:return None
 files=sorted(p for p in inv["files"] if p.endswith((".py",".gd")))
 normal=[p for p in files if not diagnosis.is_test(p)]
 if len(normal)!=3 or len(files)>12 or any(not p.endswith(".py") or not safe(p) for p in files) or any("/" in p for p in normal):return None
 sources={};size=0
 for p in files:
  raw=read_bytes(w,p);size+=len(raw);sources[p]=raw.decode("utf8")
  if size>2_000_000:return None
 csvs={}
 for p in normal:
  csvs[p]={}
  for name in wflow.companion(p,files):
   try:body=wflow.read_csv(w,name)
   except FileNotFoundError:continue
   size+=len(body)
   if size>2_000_000:return None
   csvs[p][name]=body
 return project,inv,normal,sources,csvs,numeric.stored(chat),composer.stored(chat)
def evaluate(bs,source):
 values=[]
 for b in bs:
  result=b.evaluate(source)
  if len(result)!=len(b.baseline) or "unknown" in result:raise ValueError(HOLD)
  values.extend(result)
 return values
def unique(path,source,bs):
 choices=set()
 for b in bs:
  if "fail" not in b.baseline:continue
  try:
   n=b.propose()
   if n:choices.add(n)
  except (ValueError,TypeError,SyntaxError,ArithmeticError,RecursionError):continue
 wins=[]
 for candidate in choices:
  try:
   if wflow.syntax(path,candidate)[1] and all(x=="pass" for x in evaluate(bs,candidate)):wins.append(candidate)
  except (ValueError,TypeError,SyntaxError,ArithmeticError,RecursionError):continue
 return wins[0] if len(wins)==1 else None
def inspect(goal,data):
 if data is None or wflow.named(goal,"py|gd|csv"):return None
 project,inv,normal,sources,csvs,regular,composed=data;paths=set(inv["files"])
 ranked=diagnosis.rank_sources(list(sources),sources.__getitem__,goal)
 if ranked["limited"]:return None
 strong={x["path"] for x in ranked["candidates"] if x["score"]>=5}
 candidates=[]
 for path in normal:
  if path not in strong:continue
  try:expanded,used=composer.compose(path,paths,sources)
  except (ValueError,TypeError,SyntaxError,KeyError,ArithmeticError,RecursionError):continue
  if used==set(normal)-{path}:candidates.append((path,expanded,sorted(used)))
 if len(candidates)!=1:return None
 caller,expanded,leaves=candidates[0];bs={}
 # Existing separate composition memory must also be verified, not ignored.
 for p in normal:
  try:
   items,unknown=wflow.bundles(p,sources[p],csvs[p],project,regular,sources,paths)
   if numeric.record(composed,project,p) is not None:
    bundle=wflow.saved_bundle(p,expanded if p==caller else sources[p],composed,project)
    if bundle:items.append(bundle)
   if unknown or not items or any(not getattr(b,"numeric_rows",None) or "unknown" in b.baseline for b in items):return None
   bs[p]=items
  except (ValueError,TypeError,SyntaxError,ArithmeticError,RecursionError,KeyError):return None
 baseline={p:evaluate(bs[p],expanded if p==caller else sources[p]) for p in normal}
 if any("fail" not in baseline[p] for p in normal):return None
 # Independent evidence in every source; no tiny one-off examples.
 if any(len(v)<3 for v in baseline.values()):return None
 head=f"Cel obejmuje wspólne obliczenie {safe_label(caller)}, które rzeczywiście korzysta z {', '.join(map(safe_label,leaves))}. Wszystkie trzy mają własne niezależne próby."
 edits={p:unique(p,sources[p],bs[p]) for p in leaves}
 if any(v is None for v in edits.values()) or sum(len(sources[p].encode()) for p in leaves)>4000:return head+" "+HOLD,None
 for p in leaves:
  if "\r\n" in sources[p] and "\n" not in sources[p].replace("\r\n",""):edits[p]=edits[p].replace("\r\n","\n").replace("\n","\r\n")
 try:
  before=sum(v.count("pass") for v in baseline.values());total=sum(map(len,baseline.values()))
  for p in leaves:
   partial,used=composer.compose(caller,paths,sources,{p:edits[p]})
   if used!=set(leaves) or all(x=="pass" for x in evaluate(bs[caller],partial)):return head+" "+HOLD,None
  after,used=composer.compose(caller,paths,sources,edits)
  if used!=set(leaves) or not all(x=="pass" for x in evaluate(bs[caller],after)):return head+" "+HOLD,None
 except (ValueError,TypeError,SyntaxError,ArithmeticError,RecursionError,KeyError):return head+" "+HOLD,None
 report=[head,f"Każda pojedyncza zmiana nadal nie zalicza pełnego wyniku w {safe_label(caller)}. Razem: przed {before}/{total}, po {total}/{total} niezależnych prób; wynik końcowy {baseline[caller].count('pass')}/{len(baseline[caller])} → {len(baseline[caller])}/{len(baseline[caller])}."]
 for p in leaves:report.append(f"{safe_label(p)}: przed {baseline[p].count('pass')}/{len(baseline[p])}, po {len(baseline[p])}/{len(baseline[p])}.")
 return "\n".join(report),edits
def scan(chat,goal):
 data=facts(chat);r=inspect(goal,data)
 if r is None:return None
 if facts(chat)!=data:raise RuntimeError(STALE)
 project,inv,normal,sources,csvs,regular,composed=data
 answer,edits=r
 marker={"project":project,"goal":goal,"inventory":wflow.sha(str(inv)),"sources":{p:wflow.sha(v) for p,v in sources.items()},"csv":{p:{n:wflow.sha(v) for n,v in cs.items()} for p,cs in csvs.items()},"regular":wflow.sha(regular),"composed":wflow.sha(composed),"edits":{p:wflow.sha(v) for p,v in (edits or {}).items()}}
 return answer,edits,marker
def guard(chat,edits,marker):
 for path,new in edits.items():
  if negative.blocked(chat,marker["project"],path,read_bytes(chat.s.w,path).decode("utf8"),new):raise ValueError(negative.BLOCK)
def request(chat,goal,tool,progress=None):
 allow=authority(goal,tool);w=chat.s.w
 if allow is None or w.pending or w.groups:return None
 # No content read for unrelated or large shapes.
 inv=w.list_inventory()
 if inv["truncated"] or len([p for p in inv["files"] if p.endswith((".py",".gd")) and not diagnosis.is_test(p)])!=3:return None
 import research_stop059
 window=getattr(research_stop059,"local_goal_window068",lambda:nullcontext(lambda:False))
 key=None;observed=False
 try:
  with window() as stopped:
   if stopped():return chat.result(STOP)
   import goal_contract068 as contract
   steps=[{"id":"inspect","tool":"coding_group_evidence","args":{"candidate":allow},"effect":"local_candidate" if allow else "local_read"}]
   if allow:steps.append({"id":"review","tool":"coding_group_review","args":{},"effect":"review_proposal"})
   plan=contract.build(wflow.sha(goal),chat.project_key(),steps,network="none",max_steps=2)
   r=scan(chat,goal)
   if r is None:return None
   observed=True;answer,edits,mark=r
   contract.step_result(steps[0],"verified" if edits else "inconclusive",{"source_count":len(mark["sources"]),"candidate_count":len(edits or {})},answer[:1800])
   if stopped():return chat.result(STOP)
   if not edits or not allow:return chat.result(answer+" Nie zapisałem plików ani nie uruchamiałem projektu.")
   guard(chat,edits,mark)
   rows=w.group_snapshot(list(edits))
   if any(row["old"]!=mark["sources"][row["path"]] for row in rows) or scan(chat,goal)!=r:raise RuntimeError(STALE)
   if stopped():return chat.result(STOP)
   key=w.propose_group(rows,edits)["proposal"]
   if scan(chat,goal)!=r:raise RuntimeError(STALE)
   guard(chat,edits,mark)
   if stopped():w.groups.pop(key,None);return chat.result(STOP)
   for row in w.groups[key]:row["coding_group068"]=mark
   contract.step_result(steps[1],"awaiting_approval",{"candidate_count":len(edits),"candidate_sha":contract.digest(mark["edits"])},"Dwa pliki bez zmian; jedna grupa do zatwierdzenia.")
   return chat.result(answer+" Przygotowałem jedną grupę obu zmian do zatwierdzenia. Oryginały bez zmian. Nie uruchamiałem projektu.",anchor={"kind":"project_read","project":chat.project_key(),"plan_sha":plan["plan_sha"]})
 except negative.Unavailable:
  if key:w.groups.pop(key,None)
  return chat.result(negative.UNAVAILABLE)
 except RuntimeError:
  if key:w.groups.pop(key,None)
  return chat.result(STALE)
 except (ValueError,OSError,TypeError,KeyError,UnicodeError,ArithmeticError,RecursionError) as e:
  if key:w.groups.pop(key,None)
  return chat.result(negative.BLOCK if str(e)==negative.BLOCK else HOLD) if observed else None
def verify(chat,rows):
 marks=[r.get("coding_group068") for r in rows]
 if not any(marks):return
 if not marks[0] or any(m!=marks[0] for m in marks) or not any(group is rows for group in chat.s.w.groups.values()):raise ValueError(STALE)
 try:r=scan(chat,marks[0]["goal"])
 except Exception as e:raise ValueError(STALE) from e
 edits={x["path"]:x["new_text"] for x in rows}
 if r is None or r[2]!=marks[0] or r[1]!=edits:raise ValueError(STALE)
 guard(chat,edits,marks[0])
def verify_applied(chat,rows):
 mark=rows[0]["coding_group068"];data=facts(chat)
 if data is None:raise ValueError(STALE)
 project,inv,normal,sources,csvs,regular,composed=data
 expected={**mark["sources"],**mark["edits"]}
 if project!=mark["project"] or wflow.sha(str(inv))!=mark["inventory"] or {p:wflow.sha(v) for p,v in sources.items()}!=expected or {p:{n:wflow.sha(v) for n,v in cs.items()} for p,cs in csvs.items()}!=mark["csv"] or wflow.sha(regular)!=mark["regular"] or wflow.sha(composed)!=mark["composed"]:raise ValueError(STALE)
 total=0;paths=set(inv["files"])
 for p in normal:
  items,unknown=wflow.bundles(p,sources[p],csvs[p],project,regular,sources,paths)
  expanded=sources[p]
  try:expanded,_=composer.compose(p,paths,sources)
  except (ValueError,TypeError,SyntaxError,KeyError,ArithmeticError,RecursionError):pass
  if numeric.record(composed,project,p) is not None:
   b=wflow.saved_bundle(p,expanded,composed,project)
   if b:items.append(b)
  if unknown or not items or any(not getattr(b,"numeric_rows",None) for b in items):raise ValueError(STALE)
  values=evaluate(items,expanded)
  if not values or any(x!="pass" for x in values):raise ValueError(HOLD)
  total+=len(values)
 if facts(chat)!=data:raise ValueError(STALE)
 return total
