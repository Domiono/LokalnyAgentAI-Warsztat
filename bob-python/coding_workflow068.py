"""Local evidence-first coding workflow. A host supplies an already-routed goal.

No new command syntax, no external model, no execution/import of project code,
no writes until the existing reviewed proposal is approved.
"""
import ast,hashlib,json,re
from pathlib import PurePosixPath
import diagnosis,python_lexical063,gdscript_guard049
import literal_test_evidence068 as asserts
import example_memory059 as memory,example_repair059 as numeric_repair
import function_probe059 as numeric,csv_function_tests063 as csv_numeric
import typed_function_cases067 as typed,typed_condition_repair067 as condition
import negative_lesson065 as negative
from project_audit052 import read_bytes,safe_label
from program_adapters import safe_path
from personal_memory import sensitive
from project_read import scrub
STALE="Projekt, dowody lub testy zmieniły się podczas pracy. Ponów diagnozę."
BUSY="Najpierw zakończ poprzednią propozycję."
HOLD="Nie potwierdziłem bezpiecznego planu lokalnej naprawy. Nie zmieniłem projektu."
MAX_CODE=60;MAX_TOTAL=2_000_000;MAX_FILES=6
def sha(x):return hashlib.sha256(x if isinstance(x,bytes) else x.encode("utf8")).hexdigest()
def named(goal,ext):
 return list(dict.fromkeys(re.findall(r"(?<![\w/])([A-Za-z0-9_./-]{1,140}\.(?:"+ext+r"))(?![\w]|\.[A-Za-z0-9])",goal,re.I)))
def read_csv(w,path):
 p=safe_path(w.root,path,{".csv"})
 with p.open("rb") as f:b=f.read(80001)
 if len(b)>80000:raise ValueError("limit")
 return b
def companion(path,paths):
 p=PurePosixPath(path);stem=str(p.with_suffix(""));out=[path+".cases.csv"]
 if not any(x!=path and str(PurePosixPath(x).with_suffix(""))==stem for x in paths):
  out.extend([stem+".cases.csv",str(p.parent/"tests"/(p.stem+".cases.csv"))])
 return out
class Bundle:
 def __init__(self,kind,label,baseline,evaluate,propose):
  self.kind=kind;self.label=label;self.baseline=baseline;self.evaluate=evaluate;self.propose=propose
 def report(self):
  return f"{self.kind} {self.label}: {self.baseline.count('pass')}/{len(self.baseline)} zaliczone; niepotwierdzone {self.baseline.count('unknown')}."
def numeric_bundle(path,source,rows,label,project,stored=None):
 f=numeric.Function(source,path.endswith(".gd"));cases=[(tuple(r[:-1]),r[-1]) for r in rows]
 def evaluate(body):
  fn=numeric.Function(body,path.endswith(".gd"));out=[]
  for args,expected in cases:
   try:out.append("pass" if abs(fn.call(args)-expected)<=1e-8 else "fail")
   except numeric.ZeroDivisor:out.append("fail")
   except (ValueError,TypeError,ArithmeticError):out.append("unknown")
  return out
 baseline=evaluate(source)
 def propose():
  raw=stored
  if raw is None:
   if not 3<=len(rows)<=12:return None
   _,raw=memory.apply("{}",project,"save",path,rows,source)
   if raw is None:return None
  _,candidate=numeric_repair.plan(raw,project,path,source)
  return candidate
 b=Bundle("Próby liczbowe",label,baseline,evaluate,propose);b.numeric_rows=rows;return b
def typed_bundle(path,source,csv,label):
 baseline=typed.results(path,source,csv)
 def evaluate(body):return typed.results(path,body,csv)
 def propose():return condition.candidates(path,source,csv)[-1]
 return Bundle("Próby tekstów i warunków",label,baseline,evaluate,propose)
def csv_numeric_bundle(path,source,csv,label,project):
 f=numeric.Function(source,path.endswith(".gd"));rows=csv_numeric.cases(csv,[p[0] for p in f.params])
 return numeric_bundle(path,source,rows,label,project)
def saved_bundle(path,source,raw,project):
 item=numeric_repair.record(raw,project,path)
 if item is None:return None
 f=numeric.Function(source,path.endswith(".gd"))
 if item[0]!=memory.signature(f):raise ValueError("signature")
 rows=[memory.numbers(r) for r in item[1]]
 return numeric_bundle(path,source,rows,"zapisane w projekcie",project,raw)
def bundles(path,source,csvs,project,stored,sources,paths=None):
 out=[];unknown=[];numeric_src=source
 if path.endswith(".py"):
  try:numeric.Function(source,False)
  except (ValueError,TypeError,SyntaxError,RecursionError):
   try:
    import helper_composition066
    numeric_src,_=helper_composition066.compose(path,set(paths or sources),sources)
   except (ValueError,TypeError,SyntaxError,RecursionError,KeyError,ArithmeticError):pass
 if numeric_repair.record(stored,project,path) is not None:
  try:out.append(saved_bundle(path,numeric_src,stored,project))
  except (ValueError,TypeError,ArithmeticError,RecursionError):unknown.append("zapisane próby")
 for filename,raw in csvs.items():
  csv=raw.decode("utf-8-sig");accepted=[]
  for fn in (lambda:typed_bundle(path,source,csv,filename),lambda:csv_numeric_bundle(path,numeric_src,csv,filename,project)):
   try:accepted.append(fn())
   except (ValueError,TypeError,SyntaxError,ArithmeticError,RecursionError):pass
  if len(accepted)==1:out.extend(accepted)
  else:unknown.append(filename)
 for test_path,test_source in sources.items():
  try:
   rows=asserts.extract(path,source,test_path,test_source)
   if rows is None:continue
   if all(type(v) in (int,float) for row in rows for v in row):
    out.append(numeric_bundle(path,numeric_src,rows,test_path,project))
   else:
    f=typed.Function(path,source);out.append(typed_bundle(path,source,asserts.typed_csv(f.params,rows),test_path))
  except (ValueError,TypeError,SyntaxError,ArithmeticError,RecursionError):unknown.append(test_path)
 if numeric_src!=source:
  for b in out:
   if b is not None and getattr(b,"numeric_rows",None):b.propose=lambda:None;b.composed=True
 return [x for x in out if x is not None],unknown
def syntax(path,source):
 if path.endswith(".py"):
  state,line,detail=python_lexical063.scan(source)
  if state=="error":return f"Python: wiersz {line}, {detail}.",False
  try:ast.parse(source)
  except SyntaxError as e:return f"Parser Python: błąd składni w wierszu {e.lineno or 0}.",False
  except (ValueError,RecursionError):return "Parser Python nie ukończył kontroli.",False
  return "Parser Python przyjął składnię.",True
 if path.endswith(".gd"):
  issue=gdscript_guard049.issue(source)
  return ("Ograniczona kontrola GDScript: "+issue,False) if issue else ("Ograniczona kontrola GDScript bez wykrytego błędu.",True)
 return "Brak lokalnego parsera w tym trybie.",False
def collect(chat,goal):
 w=chat.s.w;project=chat.project_key();inv=w.list_inventory();raw=numeric_repair.stored(chat);memory.checked(raw)
 if inv["truncated"]:raise ValueError("pełny spis niedostępny")
 paths=[p for p in inv["files"] if p.lower().endswith((".py",".gd")) and numeric.safe(p)]
 if not paths or len(paths)>MAX_CODE:raise ValueError("scope")
 sources={};total=0
 for p in paths:
  b=read_bytes(w,p);total+=len(b)
  if total>MAX_TOTAL:raise ValueError("size")
  sources[p]=b.decode("utf8")
 rank=diagnosis.rank_sources(paths,sources.__getitem__,goal)
 explicit=named(goal,"py|gd");csv_named=named(goal,"csv")
 if len(explicit)>1 or len(csv_named)>1:raise ValueError("scope")
 relevant=[r["path"] for r in rank["candidates"] if r["score"]>0]
 # Actual identifier/dependency evidence outranks mere filename overlap.
 strong=[r["path"] for r in rank["candidates"] if r["score"]>=5]
 if strong:relevant=strong
 limited=not explicit and (rank["limited"] or len(relevant)>MAX_FILES)
 if explicit:
  if explicit[0] not in paths or diagnosis.is_test(explicit[0]):raise ValueError("path")
  selected=explicit
 elif relevant:selected=relevant[:MAX_FILES]
 else:
  eligible=[p for p in paths if not diagnosis.is_test(p)]
  selected=eligible if len(eligible)==1 else []
 if csv_named and len(selected)!=1:raise ValueError("CSV ambiguous")
 csvs={};possible={}
 for p in selected:
  names=csv_named or companion(p,paths);possible[p]=names
  csvs[p]={}
  for name in names:
   try:b=read_csv(w,name)
   except FileNotFoundError:
    if csv_named:raise
    continue
   csvs[p][name]=b;total+=len(b)
   if total>MAX_TOTAL:raise ValueError("size")
 return project,inv,raw,paths,sources,selected,csvs,possible,limited
def scan(chat,goal,allow_proposal,*,facts=None):
 if facts is not None:facts["related_tests"]=0
 project,inv,raw,paths,sources,selected,csvs,possible,limited=collect(chat,goal)
 w=chat.s.w;report=[f"Plan lokalny: sprawdziłem spis ({len(paths)} źródeł Python/GDScript), dopasowałem {len(selected)} możliwych plików do celu."]
 if not selected:return "\n".join(report+["Nie znalazłem powiązania z jednym źródłem. Opisz, co miało się wydarzyć. Bez zmian."]),None,None
 failures=[];uncertain=limited
 if limited:report.append("Zakres powiązania źródeł jest ograniczony; nie przygotuję zapisu na tej podstawie.")
 for p in selected:
  source=sources[p];syn,valid=syntax(p,source);report.append(safe_label(p)+": "+syn)
  try:bs,unknown=bundles(p,source,csvs[p],project,raw,sources,inv["files"])
  except (ValueError,TypeError,UnicodeError,ArithmeticError,RecursionError):bs=[];unknown=["testy"]
  if facts is not None:facts["related_tests"]+=len(bs)+len(unknown)
  for b in bs:report.append(b.report())
  if not bs:report.append("Brak powiązanych, obsługiwanych prób.")
  if unknown:report.append("Niepotwierdzone źródło prób: "+", ".join(map(safe_label,unknown))+".");uncertain=True
  if any("unknown" in b.baseline for b in bs) or not valid:uncertain=True
  if any("fail" in b.baseline for b in bs):failures.append((p,bs,valid))
 # Exact evidence and newly appearing companion files are part of the proof.
 live=collect(chat,goal)
 if live!=(project,inv,raw,paths,sources,selected,csvs,possible,limited):raise RuntimeError(STALE)
 reusable=[]
 if len(failures)==1 and not uncertain:
  import coding_reuse068
  p,bs,valid=failures[0]
  reusable=coding_reuse068.find(p,sources[p],set(inv["files"]),sources,goal,bs)
  linked=coding_reuse068.related(p,sources,set(inv["files"]))
  if linked:report.append("Powiązane miejsca: "+", ".join(linked)+". Nie potwierdziłem działania wszystkich wywołań.")
  if len(reusable)==1:
   import helper_composition066
   protected=coding_reuse068.protected_caller(p,sources,set(inv["files"]),project,raw,helper_composition066.stored(chat))
   report.append(f"Znalazłem istniejącą funkcję {reusable[0][1]} w {safe_label(reusable[0][0])}, która spełnia wszystkie odczytane próby celu.")
   if protected:
    report.append("Powiązany plik ma własne próby. Nie potwierdziłem ich po delegacji; nie przygotuję zmiany.")
    return "\n".join(report+["Bez zmian."]),None,None
   report.append("Użyję jej zamiast powielać obliczenia." if allow_proposal else "Można jej użyć zamiast powielać obliczenia; bez propozycji zapisu.")
  elif len(reusable)>1:report.append("Kilka istniejących funkcji spełnia te same próby. Nie wybiorę jednej bez dodatkowego dowodu.")
 if not allow_proposal:
  return "\n".join(report+["Zakończyłem analizę bez przygotowania zapisu. Nie uruchamiałem projektu."]),None,None
 if len(failures)!=1 or uncertain:
  return "\n".join(report+["Brak jednego potwierdzonego miejsca naprawy. Nie zmieniam niczego w ciemno."]),None,None
 p,bs,valid=failures[0];source=sources[p];choices=set()
 if len(reusable)>1:return "\n".join(report+["Bez zmian."]),None,None
 if len(reusable)==1:
  choices.add(reusable[0][2])
 for b in ([] if reusable else bs):
  if "fail" not in b.baseline:continue
  try:
   candidate=b.propose()
   if candidate:choices.add(candidate)
  except (ValueError,TypeError,SyntaxError,ArithmeticError,RecursionError):continue
 verified=[]
 for candidate in choices:
  try:
   if not syntax(p,candidate)[1]:continue
   evaluated=candidate
   if reusable:
    import helper_composition066
    evaluated,used=helper_composition066.compose(p,set(inv["files"]),sources,{p:candidate})
    if used!={reusable[0][0]}:continue
   if all(b.evaluate(evaluated)==["pass"]*len(b.baseline) for b in bs):verified.append(candidate)
  except (ValueError,TypeError,SyntaxError,ArithmeticError,RecursionError):continue
 if len(verified)!=1:return "\n".join(report+["Próbowałem bezpiecznych zmian. Nie znalazłem jednej spełniającej wszystkie próbki. Bez zmian."]),None,None
 candidate=verified[0];passed=sum(b.baseline.count("pass") for b in bs);count=sum(len(b.baseline) for b in bs)
 marker={"project":project,"goal":goal,"inventory":sha(str(inv)),"memory":sha(raw),"sources":{k:sha(v) for k,v in sources.items()},"csv":{k:{n:sha(b) for n,b in c.items()} for k,c in csvs.items()},"path":p,"new":sha(candidate)}
 if reusable:marker["composed_memory"]=sha(helper_composition066.stored(chat))
 report.append(f"Zweryfikowałem jedną propozycję dla {safe_label(p)}: przed {passed}/{count}, po {count}/{count}. Wcześniej zaliczone próby zachowane. Przejrzyj i zatwierdź zapis. Nie uruchamiałem projektu.")
 return "\n".join(report),candidate,marker
def build_plan(chat,goal,allow_proposal=False):
 import goal_contract068 as contract
 if not isinstance(goal,str) or not 1<=len(goal)<=1000 or sensitive(goal) or scrub(goal)!=goal:raise ValueError(HOLD)
 steps=[{"id":"inspect","tool":"coding_evidence","args":{"candidate":bool(allow_proposal)},"effect":"local_candidate" if allow_proposal else "local_read"}]
 if allow_proposal:steps.append({"id":"review","tool":"coding_review","args":{},"effect":"review_proposal"})
 return contract.build(sha(goal),chat.project_key(),steps,network="none",max_steps=2)
def execute_step(chat,goal,plan,step,prior=None):
 """Execute one independently scoped adapter step. Private draft is ephemeral, not evidence."""
 import goal_contract068 as contract
 expected=build_plan(chat,goal,len(plan.get("steps",[]))==2)
 if not contract.valid_plan(plan) or plan!=expected or step not in expected["steps"]:raise ValueError(HOLD)
 w=chat.s.w
 if w.pending or w.groups:return contract.step_result(step,"needs_input",{},BUSY),None
 if step["id"]=="inspect":
  facts={}
  try:answer,new,mark=scan(chat,goal,step["args"]["candidate"],facts=facts)
  except (ValueError,OSError,KeyError,TypeError,UnicodeError,ArithmeticError,RuntimeError,RecursionError):return contract.step_result(step,"inconclusive",{"scope_failed":True},HOLD),None
  evidence={"candidate":new is not None,**facts}
  if mark:evidence.update(path=mark["path"],candidate_sha=mark["new"])
  return contract.step_result(step,"verified" if new is not None else "inconclusive",evidence,answer[:1800]),(answer,new,mark)
 if not prior or not prior[1] or not prior[2]:return contract.step_result(step,"inconclusive",{},"Nie przygotowano zweryfikowanej propozycji."),None
 answer=run(chat,goal,True,expected=prior)
 if w.pending:
  row=next(iter(w.pending.values()));mark=row.get("coding_workflow068")
  if mark and mark==prior[2]:return contract.step_result(step,"awaiting_approval",{"path":mark["path"],"candidate_sha":mark["new"]},"Przygotowałem zweryfikowaną propozycję do zatwierdzenia. Plik pozostał bez zmian."),None
 return contract.step_result(step,"inconclusive",{},answer[:1800]),None
def run(chat,goal,allow_proposal=False,expected=None):
 if not isinstance(goal,str) or not 1<=len(goal)<=1000 or sensitive(goal) or scrub(goal)!=goal:return HOLD
 w=chat.s.w
 if w.pending or w.groups:return BUSY
 k=None
 try:
  answer,new,mark=scan(chat,goal,allow_proposal)
  if expected is not None and (answer,new,mark)!=expected:raise RuntimeError(STALE)
  if new is None:return answer
  path=mark["path"];source=read_bytes(w,path).decode("utf8")
  if negative.blocked(chat,mark["project"],path,source,new):return negative.BLOCK
  k=w.propose(path,new,expected=sha(source.replace("\r\n","\n").replace("\r","\n")))["proposal"]
  if scan(chat,goal,True)!=(answer,new,mark):raise RuntimeError(STALE)
  if negative.blocked(chat,mark["project"],path,source,new):w.pending.pop(k,None);return negative.BLOCK
  w.pending[k].update(exact_old=sha(source),coding_workflow068=mark)
  return answer
 except negative.Unavailable:
  if k:w.pending.pop(k,None)
  return negative.UNAVAILABLE
 except RuntimeError:
  if k:w.pending.pop(k,None)
  return STALE
 except (ValueError,OSError,KeyError,TypeError,UnicodeError,ArithmeticError,RecursionError):
  if k:w.pending.pop(k,None)
  return HOLD
def verify(chat,row):
 mark=row.get("coding_workflow068")
 if mark is None:return
 try:
  if mark.get("kind")=="payload_key068":
   import payload_key_goal068
   r=payload_key_goal068.scan(chat,mark["goal"])
  else:r=scan(chat,mark["goal"],True)
 except Exception as e:raise ValueError(STALE) from e
 if r is None or r[2]!=mark or r[1]!=row.get("text") or row["path"]!=mark["path"]:raise ValueError(STALE)
 if negative.blocked(chat,mark["project"],row["path"],read_bytes(chat.s.w,row["path"]).decode("utf8"),row["text"]):raise ValueError(negative.BLOCK)
