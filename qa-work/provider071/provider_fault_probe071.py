"""Actual production web_search functions with synthetic pinned loopback transport."""
import http.client,http.server,threading,time,json,socket
from unittest.mock import patch
import web_search,public_web,search_failure068,turn_ceiling071 as ceiling
from provider_faults071 import CASES,BODY,WIKI,GITHUB,Fault,length
class HTTP(http.server.BaseHTTPRequestHandler):
 def do_GET(self):
  host=self.headers.get('Host');self.server.trace.append({'host':host,'path':self.path,'cookie':self.headers.get('Cookie'),'authorization':self.headers.get('Authorization')})
  f=self.server.fault if host==web_search.HOST else self.server.fallback.get(host)
  if f is None:raise AssertionError(host)
  if f.pause:time.sleep(.35)
  try:
   self.send_response(f.status)
   for k,v in f.headers:self.send_header(k,v)
   self.send_header('Connection','close');self.end_headers();self.wfile.write(f.body);self.wfile.flush()
  except (BrokenPipeError,ConnectionResetError):pass
 def log_message(self,*a):pass
class Pinned(http.client.HTTPConnection):
 def __init__(self,host,port):super().__init__('127.0.0.1',port,timeout=.15);self.public=host
 def request(self,m,p,body=None,headers=None,*,encode_chunked=False):return super().request(m,p,body,headers={**(headers or {}),'Host':self.public},encode_chunked=encode_chunked)
def run():
 server=http.server.ThreadingHTTPServer(('127.0.0.1',0),HTTP);server.trace=[];server.fallback={'pl.wikipedia.org':Fault('wiki',200,(('Content-Type','application/json'),length(WIKI)),WIKI),'api.github.com':Fault('github',200,(('Content-Type','application/json'),length(GITHUB)),GITHUB)};t=threading.Thread(target=server.serve_forever,daemon=True);t.start()
 transport=lambda host,ip,timeout:Pinned(host,server.server_port)
 def call(fn,q):
  server.trace=[]
  try:r=fn(q);result={'state':'received','provider':r['provider'],'urls':[x['url'] for x in r['links']]}
  except Exception as e:result={'state':'held','reason':search_failure068.reason(e),'type':type(e).__name__}
  result['trace']=list(server.trace);assert not any(x['cookie'] or x['authorization'] for x in server.trace);return result
 rows=[]
 try:
  with patch.multiple(web_search,PinnedHTTPS=transport,pinned_ip=lambda h:'93.184.216.34'):
   for f in CASES:
    server.fault=f;public_web.HOST_COOLDOWN.clear();a=call(web_search.general_html,'Publiczny artykul testowy');public_web.HOST_COOLDOWN.clear();b=call(web_search.search,'Publiczny artykul testowy');row={'id':f.id,'general':a,'fallback':b}
    if f.id=='rate_limit':row['repeat_general']=call(web_search.general_html,'Publiczny artykul testowy')
    rows.append(row)
   # Specialized public repository source then Wikipedia distinct fallback.
   public_web.HOST_COOLDOWN.clear();server.fault=next(f for f in CASES if f.id=='rate_limit');server.fallback['api.github.com']=Fault('github429',429,(('Retry-After','120'),length(GITHUB)),GITHUB);row={'id':'github429_wiki','fallback':call(web_search.search,'Publiczna dokumentacja Python')};rows.append(row)
   # No actual provider call if local only.
   server.trace=[];public_web.HOST_COOLDOWN.clear()
   with ceiling.scope(ceiling.Mode.LOCAL_ONLY): rows.append({'id':'local_only','general':call(web_search.general_html,'Publiczny artykul testowy'),'fallback':call(web_search.search,'Publiczny artykul testowy')})
 finally:public_web.HOST_COOLDOWN.clear();server.shutdown();server.server_close();t.join()
 return rows
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
