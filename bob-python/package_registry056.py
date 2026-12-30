"""Explicit public dependency metadata lookup, no install or project file upload.
https://docs.pypi.org/api/json/ ; https://docs.npmjs.com/cli/npm-view/
"""
import json,re,time
import public_web
CAP=2*1024*1024
CACHE={}
def request(text):
 m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:wersję\s+|wersje\s+|metadane\s+)?pakietu?\s+([A-Za-z0-9][A-Za-z0-9_.-]{0,79})\s+w\s+(PyPI|npm)[?!]?",text.strip())
 # 'pakietu?' matches pakiet or pakietu.
 if not m:return None
 n=m[1];registry=m[2].lower()
 if re.search(r"(?i)secret|credential|password|token|private_key",n) or ".." in n:return None
 return registry,n
def canonical(registry,name):
 return re.sub(r"[-_.]+","-",name).lower() if registry=="pypi" else name.lower()
def safe_field(value,pattern,maxlen=80):
 return value if isinstance(value,str) and len(value)<=maxlen and re.fullmatch(pattern,value) else "niepotwierdzone"
def parse(raw,registry,name):
 if len(raw)>CAP:raise ValueError("limit")
 data=json.loads(raw)
 if not isinstance(data,dict):raise ValueError("response")
 if registry=="pypi":
  info=data.get("info")
  if not isinstance(info,dict):raise ValueError("missing")
  got=info.get("name");version=info.get("version")
  req=safe_field(info.get("requires_python"),r"[A-Za-z0-9.!=<>~,* +_-]{1,80}")
  lic=safe_field(info.get("license_expression") or info.get("license"),r"[A-Za-z0-9.() +_-]{1,80}")
  platform="Python"
  url="https://pypi.org/project/"+canonical(registry,name)+"/"
 else:
  got=data.get("name");version=data.get("version");engines=data.get("engines")
  req=safe_field(engines.get("node") if isinstance(engines,dict) else None,r"[A-Za-z0-9.!=<>~^|,* +_-]{1,80}")
  lic=safe_field(data.get("license"),r"[A-Za-z0-9.() +_-]{1,80}")
  platform="Node.js"
  url="https://www.npmjs.com/package/"+canonical(registry,name)
 if not isinstance(got,str) or canonical(registry,got)!=canonical(registry,name) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",got):raise ValueError("identity")
 if not isinstance(version,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9.+!_-]{0,79}",version):raise ValueError("version")
 public_web.validate(url)
 registry_label="PyPI" if registry=="pypi" else "npm (tag latest)"
 text=f"Pakiet {got} — {registry_label}: wersja {version}.\nDeklarowane wymagania {platform}: {req}; licencja: {lic}.\nŹródło rejestru: {url}\nTo metadane od wydawcy, nie ocena bezpieczeństwa, licencji ani kompatybilności z Twoim projektem. Niczego nie instalowałem."
 return text,url
def run(registry,name):
 if registry not in ("pypi","npm") or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]{0,79}",name) or ".." in name or re.search(r"(?i)secret|credential|password|token|private_key",name):raise ValueError("name")
 key=(registry,canonical(registry,name));now=time.monotonic();prior=CACHE.get(key)
 if prior and now-prior[0]<60:return prior[1]+"\nWynik zapisany w tej sesji, bez ponownego połączenia.",prior[2]
 host="pypi.org" if registry=="pypi" else "registry.npmjs.org"
 path="/pypi/"+key[1]+"/json" if registry=="pypi" else "/"+key[1]+"/latest"
 public_web.check_cooldown(host);conn=public_web.PinnedHTTPS(host,public_web.pinned_ip(host),18)
 try:
  conn.request("GET",path,headers={"Accept":"application/json","Accept-Encoding":"identity","Connection":"close","User-Agent":"BobAI/0.56 public metadata"})
  r=conn.getresponse()
  if r.status==429:public_web.record_rate_limit(host,r.getheader("Retry-After"))
  if r.status!=200:raise ValueError("Publiczny rejestr zwrócił HTTP "+str(r.status)+".")
  if not r.getheader("Content-Type","").lower().startswith("application/json") or r.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError("format")
  text,url=parse(r.read(CAP+1),registry,name)
  if len(CACHE)>=8:CACHE.pop(next(iter(CACHE)))
  CACHE[key]=(time.monotonic(),text,url);return text,url
 finally:conn.close()
