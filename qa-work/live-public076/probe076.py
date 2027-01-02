"""One reviewed public diagnostic. No discovery fallback, arbitrary URLs or raw export."""
import argparse,contextlib,hashlib,http.client,json,re,sys,time,urllib.parse
import web_search,public_web,direct_proof068,research_audit059,page_evidence
import turn_ceiling071 as ceiling
import search_failure068
QUERY="JSON NaN Infinity"
TOPIC="NaN Infinity"
URLS=("https://docs.python.org/3.11/library/json.html","https://www.rfc-editor.org/rfc/rfc8259.html")
SEARCH=("html.duckduckgo.com","/html/?"+urllib.parse.urlencode({"q":QUERY}))
TARGETS=(SEARCH,*[public_web.validate(u) for u in URLS])
MAX_RESPONSE=(1024*1024,2*1024*1024,2*1024*1024)
BASE=public_web.PinnedHTTPS
DNS=public_web.pinned_ip
class SafetyHold(ValueError):pass
def need(ok):
 if not ok:raise SafetyHold("fixed diagnostic scope")
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(s):return sha(s.encode("utf-8"))
class Budget:
 def __init__(self):
  self.slot=None;self.used=set();self.dns=[];self.http=[];self.connections=[];self.closed=[];self.capture={};self.local_blocks=0;self.violations=0;self.pinned={};self.os_resolutions=[];self.os_connections=[]
 def check(self,ok):
  if not ok:self.violations+=1;raise SafetyHold("fixed diagnostic scope")
 @contextlib.contextmanager
 def phase(self,i):
  self.check(self.slot is None and type(i) is int and i in range(3) and i not in self.used)
  self.used.add(i);self.slot=i
  try:yield
  finally:self.slot=None
 def dns_check(self,host):
  self.check(self.slot is not None and host==TARGETS[self.slot][0] and self.slot not in self.dns)
  self.dns.append(self.slot)
 def request_check(self,host,method,path,body,headers):
  i=self.slot;self.check(i is not None and (host,path)==TARGETS[i] and method=="GET" and body is None and not any(r["slot"]==i for r in self.http))
  safe={"accept","accept-encoding","connection","user-agent"}
  self.check(isinstance(headers,dict) and set(k.lower() for k in headers)<=safe and not any(not isinstance(v,str) or "\r" in v or "\n" in v for v in headers.values()))
  event={"slot":i,"host":host,"method":"GET","path_sha256":digest(path),"http_status":None,"framing":None}
  self.http.append(event);return event
 def connect_check(self,i):
  self.check(i==self.slot and i not in self.connections);self.connections.append(i)
 def observe_socket(self,event,args):
  # Live CLI-only independent OS boundary; no unexpected hostname or socket
  # endpoint can be reached through an alternate library during this diagnostic.
  i=self.slot
  if event=="socket.getaddrinfo":
   host,port=args[:2]
   self.check(i is not None and port==443 and i in self.dns)
   allowed=TARGETS[i][0] if i not in self.pinned else self.pinned[i]
   self.check(host==allowed and (i,host) not in self.os_resolutions)
   self.os_resolutions.append((i,host))
  elif event=="socket.connect":
   addr=args[1]
   self.check(i is not None and i in self.connections and i in self.pinned and isinstance(addr,tuple) and len(addr)==2 and addr==(self.pinned[i],443) and i not in self.os_connections)
   self.os_connections.append(i)
  elif event in ("socket.gethostbyname","socket.gethostbyaddr","socket.getnameinfo","socket.sendto"):
   self.check(False)
@contextlib.contextmanager
def install(b):
 # Actual existing pinned-TLS transport and DNS implementation underneath.
 class Observed(BASE):
  def __init__(self,host,ip,timeout):
   b.check(b.slot is not None and host==TARGETS[b.slot][0] and b.slot in b.dns and public_web.public_ipv4(ip));self.probe_slot=b.slot;self.event=None
   super().__init__(host,ip,timeout)
  def request(self,method,url,body=None,headers=None,*,encode_chunked=False):
   b.check(not encode_chunked and self.probe_slot==b.slot)
   self.event=b.request_check(self.host,method,url,body,headers)
   return super().request(method,url,body,headers or {},encode_chunked=encode_chunked)
  def connect(self):
   b.connect_check(self.probe_slot);return super().connect()
  def getresponse(self):
   b.check(self.event is not None and self.event["http_status"] is None)
   response=super().getresponse();self.event["http_status"]=response.status
   framed=response.getheader("Content-Length") is not None or response.getheader("Transfer-Encoding") is not None
   self.event["framing"]=bool(framed)
   # For evidence, require framing even on direct reader. No partial data accepted.
   if response.status==200 and not framed:
    response.close();raise public_web.IncompleteDocument("No explicit diagnostic framing")
   return response
  def close(self):
   if self.probe_slot not in b.closed:b.closed.append(self.probe_slot)
   return super().close()
 def resolve(host):
  b.dns_check(host);ip=DNS(host);b.check(public_web.public_ipv4(ip));b.pinned[b.slot]=ip;return ip
 original=(web_search.PinnedHTTPS,public_web.PinnedHTTPS,web_search.pinned_ip,public_web.pinned_ip)
 try:
  web_search.PinnedHTTPS=public_web.PinnedHTTPS=Observed
  web_search.pinned_ip=public_web.pinned_ip=resolve
  yield
 finally:
  web_search.PinnedHTTPS,public_web.PinnedHTTPS,web_search.pinned_ip,public_web.pinned_ip=original
def local_preflight(b):
 with ceiling.scope(ceiling.Mode.LOCAL_ONLY):
  for call in (lambda:web_search.general_html(QUERY),*(lambda u=u:public_web.read_url(u,capture_html=lambda *args:None) for u in URLS)):
   try:call()
   except ceiling.Blocked:b.local_blocks+=1
   else:raise SafetyHold("local scope did not hold")
 need(b.local_blocks==3 and not b.used and not b.dns and not b.http and not b.connections and not b.violations)
def selftest():
 b=Budget()
 with install(b):local_preflight(b)
 # Pure guard adversarial tests; do not resolve or open a socket.
 b=Budget()
 with b.phase(0):
  for host,method,path,body,headers in [
   ("example.com","GET",SEARCH[1],None,{}),
   (SEARCH[0],"POST",SEARCH[1],None,{}),
   (SEARCH[0],"GET","/redirect",None,{}),
   (SEARCH[0],"GET",SEARCH[1],b"private",{}),
   (SEARCH[0],"GET",SEARCH[1],None,{"Cookie":"x"}),
   (SEARCH[0],"GET",SEARCH[1],None,{"Authorization":"x"})]:
   try:b.request_check(host,method,path,body,headers)
   except SafetyHold:pass
   else:raise AssertionError("guard")
  b.dns_check(SEARCH[0]);b.request_check(SEARCH[0],"GET",SEARCH[1],None,{})
  for call in (lambda:b.dns_check(SEARCH[0]),lambda:b.request_check(SEARCH[0],"GET",SEARCH[1],None,{})):
   try:call()
   except SafetyHold:pass
   else:raise AssertionError("replay")
 need(len(b.http)==1 and b.dns==[0] and b.violations==8 and not b.connections)
 print("PASS local-only 3 actual entry points blocked before DNS; fixed method/host/path/body/headers/replay guards 8/8; no network.")
def run(*,enforce_os=False):
 started=time.monotonic();b=Budget();discovery={"status":"not_attempted"};direct={}
 if enforce_os:sys.addaudithook(b.observe_socket)
 try:
  with install(b):
   local_preflight(b)
   with ceiling.scope(ceiling.Mode.LEGACY),b.phase(0):
    try:
     found=web_search.general_html(QUERY)
     urls=[x["url"] for x in found["links"]]
     need(1<=len(urls)<=5)
     discovery={"status":"actual_candidates_only","provider":"DuckDuckGo HTML","candidate_count":len(urls),"fixed_direct_urls_present":[u for u in URLS if u in urls]}
    except (ValueError,OSError,TimeoutError,http.client.HTTPException) as e:
     discovery={"status":"HOLD","provider":"DuckDuckGo HTML","reason":search_failure068.reason(e)}
   # Separate exactly predeclared direct source arm, never discovery fallback.
   original=public_web.read_url
   def direct_reader(url):
    b.check(url in URLS)
    i=URLS.index(url)+1
    with b.phase(i):
     def observer(actual,raw,mime,page):
      b.check(actual==url and page["url"]==url and isinstance(raw,bytes) and 0<len(raw)<=MAX_RESPONSE[i])
      b.check(i not in b.capture)
      body=page.get("actual_body069",[])
      b.capture[i]={"url":actual,"mime":mime.split(";",1)[0].strip().lower(),"bytes":len(raw),"body_sha256":sha(raw),"rows":list(body)}
     return original(url,capture_html=observer)
   public_web.read_url=direct_reader
   try:
    with ceiling.scope(ceiling.Mode.LEGACY):
     _,anchor=direct_proof068.run(URLS[0],URLS[1],TOPIC)
   finally:public_web.read_url=original
   slots=anchor.get(direct_proof068.KEY,[])
   need(len(slots)==2)
   for i,url in enumerate(URLS,1):
    slot=slots[i-1];need(slot["requested"]==url)
    cap=b.capture.get(i)
    row={"requested":url,"slot_state":slot["state"],"reason":slot.get("issue"),"body_read":cap is not None,"source_quote_match":False,"semantic_marker":False}
    if cap is not None:
     row.update({k:v for k,v in cap.items() if k!="rows"})
     source=slot.get("source")
     if type(source) is int and source>0:
      accepted=anchor["read_sources"][source-1];need(accepted["url"]==url)
      quotes=research_audit059.quoted(accepted)
      # Match against actual captured body, never snippets/title. Exact source indexes retained.
      actual={public_web.clean(x,350) for x in cap["rows"] if isinstance(x,str)}
      exact=[v for v in quotes if v in actual and {"nan","infinity"}<=page_evidence.local_keys(v)]
      row["source_quote_match"]=bool(exact)
      row["quote_digests"]=[digest(v) for v in exact]
      row["quote_indexes"]=[n for n in accepted.get("citation_indexes",[]) if accepted["excerpts"][n] in exact]
      # Conservative lexical marker, not a model conclusion. If absent, HOLD.
      if i==1:
       row["semantic_marker"]=any(re.search(r"(?i)\bdefault\b",v) and re.search(r"(?i)\b(?:accepts?|outputs?|encoded|used)\b",v) for v in exact)
      else:
       row["semantic_marker"]=any(re.search(r"(?i)\bnot permitted\b",v) for v in exact)
    direct[str(i)]=row
   # Successful captures must not have undisclosed extra transport activity.
   need(b.used=={0,1,2} and len(b.http)<=3 and len(b.dns)<=3 and len(b.connections)<=3 and b.violations==0)
 except SafetyHold:
  return {"status":"HOLD_SCOPE_GUARD","network_requests":len(b.http),"scope_violations":b.violations,"discovery":discovery,"direct":direct}
 finally:
  # Source text stays in-memory only, never persisted/exported.
  b.capture.clear()
 pass_direct=all(direct.get(str(i),{}).get("source_quote_match") and direct[str(i)]["semantic_marker"] for i in (1,2))
 return {"status":"PASS_DIAGNOSTIC" if pass_direct and discovery["status"]=="actual_candidates_only" else "HOLD_PARTIAL_OR_UNAVAILABLE","discovery":discovery,"direct":direct,"actual_http":b.http,"attempt_count":len(b.http),"dns_count":len(b.dns),"tls_connection_count":len(b.connections),"os_socket_connect_count":len(b.os_connections),"live_os_guard":enforce_os,"local_scope_held_before_dns":b.local_blocks==3,"scope_violations":b.violations,"both_exact_direct_semantic_markers":pass_direct,"direct_does_not_prove_discovery":True,"not_truth_or_independence_or_physical_device":True,"elapsed_ms":round((time.monotonic()-started)*1000)}
if __name__=="__main__":
 p=argparse.ArgumentParser();g=p.add_mutually_exclusive_group(required=True);g.add_argument("--self-test",action="store_true");g.add_argument("--reviewed-live-public076",action="store_true");a=p.parse_args()
 if a.self_test:selftest()
 else:
  try:result=run(enforce_os=True)
  except Exception:
   # Unknown internal/provider exceptions must not print source bodies/URLs or raw details.
   print(json.dumps({"status":"HOLD_INTERNAL_DIAGNOSTIC_FAILURE","raw_exception_not_exported":True}));sys.exit(2)
  print(json.dumps(result,sort_keys=True,ensure_ascii=False));sys.exit(2 if result["status"]=="HOLD_SCOPE_GUARD" else 0)
