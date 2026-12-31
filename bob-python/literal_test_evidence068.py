"""Read-only extraction of ordinary direct Python assert examples.

Exact project import and literal arguments/expectation; no imports executed.
Unsupported references to the tested function are held, not silently skipped.
"""
import ast, math,csv,io,re
from pathlib import PurePosixPath
import diagnosis
from function_probe059 import safe
from typed_function_cases067 import bounded
class Unsupported(ValueError):pass
def need(b):
 if not b:raise Unsupported("unsupported assertion evidence")
def literal(n):
 if isinstance(n,ast.Constant) and type(n.value) in (str,bool,int,float):v=n.value
 elif isinstance(n,ast.UnaryOp) and isinstance(n.op,ast.USub) and isinstance(n.operand,ast.Constant) and type(n.operand.value) in (int,float):v=-n.operand.value
 else:raise Unsupported("literal")
 if type(v)==str:return bounded(v)
 if type(v) in (int,float):need(math.isfinite(v) and abs(v)<=99_999_999)
 return v
def extract(path,source,test_path,test_source):
 if not path.endswith(".py") or not test_path.endswith(".py") or not diagnosis.is_test(test_path) or not safe(path):return None
 module=".".join(PurePosixPath(path).with_suffix("").parts)
 try:body=ast.parse(source);tree=ast.parse(test_source)
 except SyntaxError:return None
 fns=[d for d in body.body if isinstance(d,ast.FunctionDef)]
 if len(fns)!=1:return None
 f=fns[0];imports=[]
 for d in tree.body:
  if isinstance(d,ast.ImportFrom) and d.level==0 and d.module==module:
   imports.extend(a for a in d.names if a.name==f.name or a.name=="*")
 if not imports:return None
 need(len(imports)==1 and imports[0].name==f.name)
 alias=imports[0].asname or f.name;rows=[];accepted=set()
 for d in tree.body:
  if not isinstance(d,ast.FunctionDef):continue
  relevant=any(isinstance(n,ast.Name) and n.id==alias for n in ast.walk(d))
  if not relevant:continue
  need(d.name.startswith("test_") and not d.decorator_list and not d.args.args and not d.args.posonlyargs and not d.args.kwonlyargs and not d.args.vararg and not d.args.kwarg)
  for statement in d.body:
   need(isinstance(statement,ast.Assert) and statement.msg is None);cmp=statement.test
   need(isinstance(cmp,ast.Compare) and len(cmp.ops)==1 and isinstance(cmp.ops[0],ast.Eq));call=cmp.left
   need(isinstance(call,ast.Call) and isinstance(call.func,ast.Name) and call.func.id==alias and not call.keywords and 1<=len(call.args)<=3)
   accepted.add(id(call.func));rows.append([literal(n) for n in call.args]+[literal(cmp.comparators[0])])
 need(rows and len(rows)<=100)
 need(all(id(n) in accepted for n in ast.walk(tree) if isinstance(n,ast.Name) and n.id==alias))
 # Function/class names and other import alias declarations may shadow the bound name.
 need(not any(isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name==alias for n in ast.walk(tree)))
 for n in ast.walk(tree):
  if isinstance(n,(ast.Import,ast.ImportFrom)):
   for a in n.names:
    if (a.asname or a.name.split(".")[0])==alias:need(a is imports[0])
 return rows
def typed_csv(params,rows):
 def cell(v):
  if type(v)==str:return "tekst:"+bounded(v)
  if type(v)==bool:return "bool:"+str(v).lower()
  if type(v)==int:return "int:"+str(v)
  raise Unsupported("type")
 out=io.StringIO();w=csv.writer(out,delimiter=";",lineterminator="\n");w.writerow(params+["expected"])
 for r in rows:w.writerow([cell(x) for x in r])
 return out.getvalue()
