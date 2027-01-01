"""Actual current search/strict read/typed evidence and ordinary legacy research.
Only fixed synthetic public-looking URLs routed to local HTTP; no external I/O."""
import http.client,http.server,threading,urllib.parse,json
from unittest.mock import patch
import web_search,public_web,typed_research071 as typed,research,current_research066,goal_public_research068 as legacy,turn_ceiling071 as ceiling,research_audit059
from locked_discovery071 import CASES
class Fixture(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  host=self.headers.get('Host');self.server.trace.append((host,self.path));case=self.server.case
  assert self.headers.get('Cookie') is None and self.headers.get('Authorization') is None
  if host==web_search.HOST:
   assert urllib.parse.parse_qs(urllib.parse.urlsplit(self.path).query).get('q');raw=case.search.encode()
  else:
   k=(host.lower(),self.path);mapping={public_web.validate(u):p.encode() for u,p in case.pages};assert k in mapping,(case.id,k,list(mapping));raw=mapping[k]
  self.send_response(200);self.send_header('Content-Type','text/html');self.send_header('Content-Length',str(len(raw)));self.end_headers();self.wfile.write(raw)
 def log_message(self,*a):pass
class Pinned(http.client.HTTPConnection):
 def __init__(self,host,port,timeout):super().__init__('127.0.0.1',port,timeout=timeout);self.approved=host
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):return super().request(m,p,body,headers={**(headers or {}),'Host':self.approved},encode_chunked=encode_chunked)
def runs(cases=CASES):
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),Fixture);server.trace=[];worker=threading.Thread(target=server.serve_forever,daemon=True);worker.start();transport=lambda h,ip,timeout:Pinned(h,server.server_port,timeout)
 try:
  with patch.multiple(web_search,PinnedHTTPS=transport,pinned_ip=lambda h:'93.184.216.34',specialized=lambda *a:(_ for _ in ()).throw(ValueError('no external fixture fallback'))),patch.multiple(public_web,PinnedHTTPS=transport,pinned_ip=lambda h:'93.184.216.34'):
   for c in cases:
    server.case=c;server.trace=[];q=current_research066.request(c.question);route='current' if q else 'natural';q=q or research.query(c.question);assert legacy.authorized(c.question,q,route),(c.id,q,route)
    try:r=web_search.general_html(q);links=r['links'];state='received'
    except (ValueError,OSError):links=[];state='held'
    search_trace=list(server.trace);assert len(search_trace)==1
    server.trace=[];goal=typed.Goal('scope',c.question,q,route,(typed.Criterion('pole1','number',c.label+': ','.','MiB'),),True);review=typed.Review(b'd'*32,goal,lambda sha:True,enabled=True,now=lambda:1000);p=review.preview();assert not server.trace;r=review.run(p['token'],p['plan_sha'],explicit_event=True);b=r['body'];assert typed.verify(b'd'*32,goal,r,1000);assert not b['truth_verified'] and not b['current_verified'];trace=list(server.trace);assert 1<=len(trace)<=6 and trace[0][0]==web_search.HOST
    server.trace=[]
    if c.hold:ordinary=None;ordinary_trace=[]
    else:
     answer,anchor=legacy.run(c.question,q,route,now=1000);ordinary={'state':anchor.get('source_synthesis068',{}).get('state'),'sources':anchor.get('sources',[]),'rows':[(row['url'],parts) for _,row,parts in research_audit059._sources(anchor)],'answer':answer};ordinary_trace=list(server.trace)
    yield {'id':c.id,'expected_urls':c.expected_urls,'expected_values':c.expected_values,'hold':c.hold,'state':state,'links':links,'search_trace':search_trace,'typed_state':b['search_state'],'typed_sources':[e['url'] for e in b['criteria'][0]['evidence']],'typed_values':[e['value'] for e in b['criteria'][0]['evidence']],'typed_trace':trace,'typed_attempts':b['attempts'],'ordinary':ordinary,'ordinary_trace':ordinary_trace}
 finally:server.shutdown();server.server_close();worker.join()
if __name__=='__main__':print(json.dumps(list(runs()),ensure_ascii=False,indent=2))
