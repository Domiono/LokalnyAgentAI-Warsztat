"""Rebuilt 070 HOLD: typed generic offline app graph, not arbitrary source."""
import base64,hashlib,html,json,re
from decimal import Decimal
from pathlib import Path
import goal_contract068 as c
from native_calc069 import parse_formula
from personal_memory import sensitive
from project_read import scrub
class Hold(ValueError): pass
ID=re.compile(r"[a-z][a-z0-9_]{0,20}")
LABEL=re.compile(r"[A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż][A-Za-z0-9ĄĆĘŁŃÓŚŹŻąćęłńóśźż .,()_%/-]{0,63}")
NUM=re.compile(r"-?[0-9]{1,12}(?:\.[0-9]{1,6})?")
DENY={"eval","script","alert","window","document","function","fetch","haslo","token","password","secret","constructor","prototype","__proto__"}
RUNTIME=Path(__file__).with_name("flow_runtime.js").read_bytes()
RUNTIME_SHA="4dec609df144b3a81bb7496a25c3c22f2fa3f20f68ad4a7b5667ec82e4c3f86d"
def sha(b):return hashlib.sha256(b).hexdigest()
def label(s):
 if not isinstance(s,str) or not LABEL.fullmatch(s) or s.strip()!=s or sensitive(s) or scrub(s)!=s:raise Hold("label")
 return s
def num(s):
 if not isinstance(s,str) or not NUM.fullmatch(s):raise Hold("number")
 return Decimal(s)
def compile_goal(g):
 if not isinstance(g,dict) or set(g)!={"platform","network","title","nodes","outputs"} or g["platform"]!="offline_browser" or g["network"]!="none" or not c.bounded_json(g,8500):raise Hold("goal")
 title=label(g["title"]);ns=g["nodes"];outs=g["outputs"]
 if not isinstance(ns,list) or not 1<=len(ns)<=18 or not isinstance(outs,list) or not 1<=len(outs)<=8:raise Hold("count")
 by={};deps={};types={}
 for n in ns:
  if not isinstance(n,dict) or not isinstance(n.get("id"),str) or not ID.fullmatch(n["id"]) or n["id"] in by or n["id"] in DENY:raise Hold("id")
  i=n["id"];op=n.get("op")
  if op=="number" and set(n)=={"id","op","label","min","max","integer"}:
   label(n["label"])
   if type(n["integer"]) is not bool or num(n["min"])>num(n["max"]):raise Hold("range")
   deps[i]=[];types[i]="number";by[i]=dict(n)
  elif op=="formula" and set(n)=={"id","op","expression"}:
   p=parse_formula(n["expression"]);deps[i]=p["names"];types[i]="number";by[i]={"id":i,"op":op,"names":p["names"],"ops":p["ops"]}
  elif op=="compare" and set(n)=={"id","op","left","right","relation"} and n["relation"] in ("gte","lte","gt","lt","eq") and isinstance(n["left"],str) and isinstance(n["right"],str):
   deps[i]=[n["left"],n["right"]];types[i]="boolean";by[i]=dict(n)
  elif op=="select" and set(n)=={"id","op","condition","yes","no"} and isinstance(n["condition"],str):
   label(n["yes"]);label(n["no"]);deps[i]=[n["condition"]];types[i]="text";by[i]=dict(n)
  else:raise Hold("unsupported-op")
 for i,ds in deps.items():
  expected="boolean" if by[i]["op"]=="select" else "number"
  if any(k not in types or types[k]!=expected or k==i for k in ds):raise Hold("type-or-reference")
 if not 1<=sum(n["op"]=="number" for n in by.values())<=6:raise Hold("inputs")
 order=[];done=set()
 while len(done)<len(by):
  available=sorted(i for i,ds in deps.items() if i not in done and set(ds)<=done)
  if not available:raise Hold("cycle")
  for i in available:order.append(by[i]);done.add(i)
 output=[];seen=set();reachable=set()
 def visit(i):
  if i in reachable:return
  reachable.add(i)
  for k in deps[i]:visit(k)
 for o in outs:
  if not isinstance(o,dict) or set(o)!={"ref","label"} or not isinstance(o["ref"],str) or o["ref"] not in by or o["ref"] in seen:raise Hold("output")
  label(o["label"]);seen.add(o["ref"]);visit(o["ref"]);output.append(dict(o))
 if reachable!=set(by):raise Hold("unused")
 return {"title":title,"nodes":order,"outputs":output}
def render(spec):
 if sha(RUNTIME)!=RUNTIME_SHA:raise Hold("runtime")
 encoded=json.dumps(spec,ensure_ascii=True,separators=(",",":"),sort_keys=True).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
 csp=base64.b64encode(bytes.fromhex(RUNTIME_SHA)).decode()
 head=f'''<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; script-src 'sha256-{csp}'; style-src 'unsafe-inline'; connect-src 'none'; base-uri 'none'; form-action 'none'"><title>{html.escape(spec["title"])}</title><style>body{{font:18px system-ui;max-width:38rem;margin:2rem auto;padding:0 1rem;background:#17212a;color:white}}label{{display:block;margin:1rem 0}}input,button{{box-sizing:border-box;font:inherit;padding:.65rem;width:100%;margin:.3rem 0}}small{{display:block;color:#cadde1}}button{{background:#aee4d7;color:#17212a}}output{{display:block;margin:1rem 0;line-height:1.6}}</style></head><body><h1>{html.escape(spec["title"])}</h1><p>Działa offline. Dane nie są zapisywane. Wyniki zaokrąglone do 6 miejsc po przecinku.</p><div id="fields"></div><button type="button" id="calculate">Oblicz</button><output id="result" aria-live="polite"></output><script type="application/json" id="spec">{encoded}</script><script>'''
 return head.encode()+RUNTIME+b"</script></body></html>\n"
def create(g,expected_sha):
 if c.digest(g)!=expected_sha:raise Hold("goal")
 spec=compile_goal(g);raw=render(spec)
 return raw,{"kind":"offline_flow_app070","goal_sha":expected_sha,"source_sha":sha(raw),"runtime_sha":RUNTIME_SHA,"spec_sha":c.digest(spec),"size":len(raw),"platform":"offline_browser","network_used":False,"data_persistence":False,"apk_ready":False,"device_tested":False,"nodes":len(spec["nodes"]),"outputs":len(spec["outputs"])}
def verify(g,expected_sha,raw,receipt):
 try:return create(g,expected_sha)==(raw,receipt)
 except (ValueError,TypeError,KeyError,RecursionError):return False
