"""Compare explicit public package releases against an explicit Python target."""
import json,re,http.client
import public_web
from pypi_info059 import check,NAME,CAP
BAD="Nie potwierdziłem porównania wersji w PyPI. Podaj publiczny pakiet, dwie wersje liczbowe i wersję Pythona."
V=r"(?:0|[1-9][0-9]{0,3})(?:\.(?:0|[1-9][0-9]{0,3})){1,2}"
def request(text):
 m=re.fullmatch(r"(?iu)(?:porównaj|porownaj)\s+(?:wersje\s+)?pakietu\s+("+NAME+r")\s+("+V+r")\s+i\s+("+V+r")\s+dla\s+Pythona\s+("+V+r")\s+w\s+PyPI[?!]?",text.strip())
 return m.groups() if m else None
def ver(v):
 if not re.fullmatch(V,v):raise ValueError(BAD)
 nums=tuple(map(int,v.split(".")));return nums+(0,)*(3-len(nums))
def compatible(req,target):
 if not isinstance(req,str) or not req or len(req)>120:return None
 value=ver(target);clauses=req.split(",")
 if len(clauses)>12:return None
 results=[]
 for clause in clauses:
  m=re.fullmatch(r"\s*(>=|<=|==|!=|~=|>|<)\s*("+V+r")(\.\*)?\s*",clause)
  if not m:return None
  op,v,wild=m.groups();num=ver(v)
  if wild:
   if op not in ("==","!="):return None
   part=len(v.split("."));equal=value[:part]==num[:part];results.append(equal if op=="==" else not equal)
  elif op=="~=":
   major,minor,patch=num;upper=(major+1,0,0) if len(v.split("."))==2 else (major,minor+1,0)
   results.append(num<=value<upper)
  else:results.append({">=":value>=num,"<=":value<=num,"==":value==num,"!=":value!=num,">":value>num,"<":value<num}[op])
 return all(results)
def parse(data,name,version):
 if len(data)>CAP:raise ValueError(BAD)
 d=json.loads(data);i=d["info"];req=i.get("requires_python")
 if check(i["name"])!=check(name) or i["version"]!=version or req is not None and (not isinstance(req,str) or len(req)>120 or not re.fullmatch(r"[0-9A-Za-z .<>=!~,*+()_-]*",req)):raise ValueError(BAD)
 urls=d["urls"]
 if not isinstance(urls,list) or len(urls)>300:raise ValueError(BAD)
 return req,sum(isinstance(u,dict) and u.get("yanked") is False and u.get("packagetype")=="bdist_wheel" for u in urls)
def read(name,version):
 key=check(name);ver(version);host="pypi.org";public_web.check_cooldown(host)
 c=public_web.PinnedHTTPS(host,public_web.pinned_ip(host),18)
 try:
  c.request("GET","/pypi/"+key+"/"+version+"/json",headers={"Accept":"application/json","Accept-Encoding":"identity","Connection":"close","User-Agent":"BobAI/0.63 public PyPI release"})
  r=c.getresponse()
  if r.status==429:public_web.record_rate_limit(host,r.getheader("Retry-After"))
  if r.status!=200 or not r.getheader("Content-Type","").lower().startswith("application/json") or r.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError(BAD)
  return parse(r.read(CAP+1),name,version)
 finally:c.close()
def compare(cmd):
 name,v1,v2,target=cmd;key=check(name)
 if v1==v2:raise ValueError(BAD)
 ver(v1);ver(v2);n=ver(target)
 links=[];lines=[];good=[]
 for v in (v1,v2):
  try:
   req,wheels=read(name,v);ok=compatible(req,target);good.append(ok is True)
   state="zgodna deklaracja" if ok is True else "niezgodna deklaracja" if ok is False else "niepotwierdzona zgodność"
   detail=f"{v}: {state}; requires-python {req or 'nie podano'}; aktywne wheel {wheels}."
   links.append({"label":key+" "+v,"url":"https://pypi.org/project/"+key+"/"+v+"/","snippet":detail});lines.append(detail+f" [S{len(links)}]")
  except public_web.RateLimit:
   lines.append(f"{v}: odczyt wstrzymany przez limit PyPI.");break
  except (OSError,ValueError,TypeError,KeyError,AttributeError,TimeoutError,http.client.HTTPException):lines.append(f"{v}: nie potwierdziłem metadanych wydania.")
 report=f"Porównałem deklaracje dla Python {n[0]}.{n[1]}.{n[2]}; potwierdzone wydania {len(links)}/2.\n"+"\n".join(lines)+"\nNie sprawdzam zgodności ABI, systemu operacyjnego, zależności ani instalacji. To deklaracje wydawcy, nie pełny test uruchomienia."
 return report,links
def handle(chat,cmd):
 try:
  answer,links=compare(cmd)
  if links:answer+="\n"+"\n".join(f"[S{i}] {r['url']}" for i,r in enumerate(links,1))
  return chat.result(answer,anchor={"kind":"search","query":" ".join(cmd),"links":links,"scope":"pypi"} if links else None)
 except (ValueError,TypeError,KeyError):return chat.result(BAD)
