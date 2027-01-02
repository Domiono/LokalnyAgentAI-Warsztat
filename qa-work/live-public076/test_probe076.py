"""Offline lower-transport doubles; actual production parsing/read/citation path."""
import io,http.client,json,sys
import probe076 as P
def audit(event,args):
 if event.startswith("socket."):raise AssertionError("offline test forbids socket")
sys.addaudithook(audit)
class FakeSocket:
 def __init__(self,body):self.body=io.BytesIO(body)
 def makefile(self,*args,**kwargs):return self.body
class Wire:
 # No socket, DNS or external requests. Exercise real HTTPResponse parser.
 responses={};seen=[]
 def __init__(self,host,ip,timeout):self.host=host
 def request(self,method,path,body=None,headers=None,*,encode_chunked=False):
  self.connect();assert (self.host,path) in self.responses
  self.seen.append((self.host,path));self.raw=self.responses[(self.host,path)]
 def connect(self):pass
 def getresponse(self):
  r=http.client.HTTPResponse(FakeSocket(self.raw));r.begin();return r
 def close(self):pass
def response(status,body,*,framed=True,location=None):
 body=body.encode();headers=["HTTP/1.1 "+str(status)+" test","Content-Type: text/html","Connection: close"]
 if framed:headers.append("Content-Length: "+str(len(body)))
 if location:headers.append("Location: "+location)
 return ("\r\n".join(headers)+"\r\n\r\n").encode()+body
def scenario(name,search,u,v,expected):
 Wire.responses=dict(zip(P.TARGETS,(search,u,v)));Wire.seen=[]
 old_base,old_dns=P.BASE,P.DNS;P.BASE=Wire;P.DNS=lambda h:"93.184.216.34"
 try:r=P.run()
 finally:P.BASE,P.DNS=old_base,old_dns
 assert Wire.seen==list(P.TARGETS),Wire.seen
 assert r["attempt_count"]==3 and r["local_scope_held_before_dns"] and r["scope_violations"]==0
 assert r["status"]==expected,r
 print(json.dumps({"case":name,"status":r["status"],"discovery":r["discovery"]["status"],"direct":[r["direct"][str(i)]["slot_state"] for i in (1,2)],"semantic":[r["direct"][str(i)]["semantic_marker"] for i in (1,2)],"attempts":r["attempt_count"],"offline":True}))
 return r
def page(text):return "<html><head><title>Fixture metadata</title></head><body><main><p>"+text+"</p><p hidden>Do not export this hidden sentence.</p></main></body></html>"
search=response(200,'<html><body><a class="result__a" href="'+P.URLS[0]+'">Official docs fixture</a></body></html>')
py=response(200,page("By default this fixture accepts NaN and Infinity in its sample implementation."))
rfc=response(200,page("In this fixture NaN and Infinity are not permitted by the stated grammar."))
r=scenario("eligible-discovery-and-both-exact-quotes",search,py,rfc,"PASS_DIAGNOSTIC")
assert r["both_exact_direct_semantic_markers"] and all(r["direct"][str(i)]["source_quote_match"] for i in (1,2))
r=scenario("HTTP202-discovery-hold-separate-direct",response(202,"challenge fixture"),py,rfc,"HOLD_PARTIAL_OR_UNAVAILABLE")
assert r["discovery"]["reason"]=="HTTP 202" and r["both_exact_direct_semantic_markers"]
r=scenario("redirect-no-follow",search,response(302,"",location="https://example.org/no"),rfc,"HOLD_PARTIAL_OR_UNAVAILABLE")
assert r["direct"]["1"]["slot_state"]=="failed" and r["direct"]["1"]["body_read"] is False
r=scenario("unframed-read-hold",search,py,response(200,page("NaN and Infinity are not permitted in this fixture."),framed=False),"HOLD_PARTIAL_OR_UNAVAILABLE")
assert r["direct"]["2"]["body_read"] is False
r=scenario("actual-read-not-semantic-proof",search,py,response(200,page("This fixture discusses NaN and Infinity but does not state the grammar rule.")),"HOLD_PARTIAL_OR_UNAVAILABLE")
assert r["direct"]["2"]["source_quote_match"] and not r["direct"]["2"]["semantic_marker"]
# OS boundary itself: pure event calls, never networking.
b=P.Budget()
with b.phase(0):
 b.dns_check(P.SEARCH[0]);b.observe_socket("socket.getaddrinfo",(P.SEARCH[0],443,0,0,0))
 b.pinned[0]="93.184.216.34";b.connect_check(0)
 b.observe_socket("socket.getaddrinfo",("93.184.216.34",443,0,0,0))
 for event,args in (("socket.getaddrinfo",("else.example.org",443,0,0,0)),("socket.connect",(None,("127.0.0.1",443))),("socket.connect",(None,("93.184.216.34",80))),("socket.getnameinfo",(("93.184.216.34",443),0)),("socket.sendto",(None,("93.184.216.34",443)))):
  try:b.observe_socket(event,args)
  except P.SafetyHold:pass
  else:raise AssertionError("OS guard")
 b.observe_socket("socket.connect",(None,("93.184.216.34",443)))
 try:b.observe_socket("socket.connect",(None,("93.184.216.34",443)))
 except P.SafetyHold:pass
 else:raise AssertionError("OS replay")
assert b.violations==6 and b.os_connections==[0]
print("PASS 6 independent OS guard adversarial event fixtures; no socket.")
print("PASS 5 offline fixture cases; actual parsing/capture/quote selection + separation, 0 OS socket calls. No live claim.")
