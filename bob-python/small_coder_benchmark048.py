"""Small-model evaluation only, no real project or execution of proposed arbitrary code."""
import ast,hashlib,json,tempfile,time,re,sys,resource
from pathlib import Path
from agent import Agent,Workspace,Memory,LocalModel
from chat_agent import intent
from diagnosis import diagnose
from coasting_check import detect,verify
from coding_case047 import SOURCE as COAST,TASK as COAST_TASK
CASES=[
 ("coast", "vehicle_controller.gd", COAST, COAST_TASK, None),
 ("counter", "counter.py", "def add_item(count, limit):\n    return min(count - 1, limit)\n", "Błąd licznika. Gdy dodaję przedmiot, liczba się zmniejsza. Ma rosnąć o jeden aż do limitu. Znajdź przyczynę i pokaż poprawkę, nic nie zapisuj.", [
 "def add_item(count, limit):\n    return min(count + 1, limit)\n",
 "def add_item(count, limit):\n    return min(1 + count, limit)\n"]),
 ("settings", "settings.py", "def enabled(value):\n    return bool(value)\n", "Błąd w ustawieniach. Tekst false włącza opcję zamiast ją wyłączać, tekst true ma ją włączać. Popraw to, nie zapisuj pliku.", [
 "def enabled(value):\n    return value.lower() == 'true'\n",
 "def enabled(value):\n    return value.strip().lower() == 'true'\n",
 "def enabled(value):\n    return value == 'true'\n",
 "def enabled(value):\n    return value.lower() in ('true',)\n",
 "def enabled(value):\n    return value == 'true' if isinstance(value, str) else bool(value)\n"]),
 ("discount", "price.py", "def total(price, discount):\n    return price * (1 + discount)\n", "Rabat 10 procent. Powinienem zapłacić 90 zamiast 110 przy cenie 100. Znajdź błąd i pokaż poprawkę, nie zapisuj.",[
 "def total(price, discount):\n    return price * (1 - discount)\n",
 "def total(price, discount):\n    return price - price * discount\n"]),
]
def accepted(path,task,source,proposed,expected):
    if path.endswith(".gd"):return verify(source,proposed,detect(task,source))
    try:
        # Exact safe AST equivalence to known expected pure functions; no model code execution.
        got=ast.dump(ast.parse(proposed),include_attributes=False)
        return any(got==ast.dump(ast.parse(x),include_attributes=False) for x in expected)
    except SyntaxError:return False
def main():
 rows=[]
 for name,path,source,task,expected in CASES:
  start=time.monotonic();row={"case":name,"intent":intent(task),"correct":False}
  try:
   with tempfile.TemporaryDirectory() as td:
    root=Path(td);target=root/path;target.write_text(source)
    (root/"unrelated.py").write_text("def label():\n    return 'sample'\n")
    model=LocalModel(8080);w=Workspace(root);a=Agent(w,Memory(":memory:"),model,network=False)
    answer,detail=diagnose(a,task);row.update(answer=answer,detail=detail,original_unchanged=target.read_text()==source,decoy_unchanged=(root/"unrelated.py").read_text()=="def label():\n    return 'sample'\n")
    if detail and detail["proposal"] in w.pending:
      proposed=w.pending[detail["proposal"]]["text"];row["proposal"]=proposed
      row["correct"]=bool(detail["path"]==path and row["original_unchanged"] and row["decoy_unchanged"] and len(w.pending)==1 and accepted(path,task,source,proposed,expected))
  except Exception as e:row["error"]=str(e)[:400]
  row["seconds"]=round(time.monotonic()-start,1);rows.append(row);print(name,row["correct"],row["seconds"],flush=True)
 out=Path("../result");out.mkdir(exist_ok=True)
 report={"profile":sys.argv[1],"rows":rows,"score":sum(r["correct"] for r in rows),"total":len(rows),"note":"Synthetic held-out simple tasks, restricted exact AST or coast validation; no model code execution and no claim of general coding ability."}
 (out/(sys.argv[1]+".json")).write_text(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
