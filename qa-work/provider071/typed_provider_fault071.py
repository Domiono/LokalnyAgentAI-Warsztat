"""Actual unified typed review adapter with real local HTTP and production search/read."""
import json,threading,copy,html
from unittest.mock import patch
from http.server import ThreadingHTTPServer
import web_search,public_web,typed_research071 as typed,research,goal_public_research068 as legacy,turn_ceiling071 as ceiling
from provider_faults071 import Fault,length
from provider_fault_probe071 import HTTP,Pinned
K=b't'*32; QUESTION='Ile wynosi limit pamięci narzędzia Feral w MiB?'; CRITERION=typed.Criterion('pole1','number','Limit pamięci narzędzia Feral: ','.','MiB')
URLS=['https://rate.example.org/docs','https://www.rate.example.org/alternate','https://redirect.example.org/docs','https://trunc.example.org/docs','https://valid.example.org/docs']
def source(v):return ('<html><body><main><p>Limit pamięci narzędzia Feral: '+str(v)+' MiB.</p></main></body></html>').encode()
def links(urls):return ''.join('<a class="result__a" href="'+url+'">Dokumentacja</a><a class="result__snippet" href="'+url+'">777 MiB fake snippet</a>' for url in urls).encode()
def run():
 s=ThreadingHTTPServer(('127.0.0.1',0),HTTP);s.trace=[];s.fallback={};t=threading.Thread(target=s.serve_forever,daemon=True);t.start();transport=lambda h,ip,timeout:Pinned(h,s.server_port);rows=[]
 def call(name,mode='legacy'):
  q=research.query(QUESTION);assert legacy.authorized(QUESTION,q,'natural');g=typed.Goal('scope',QUESTION,q,'natural',(CRITERION,),True);r=typed.Review(K,g,lambda x:True,enabled=True,now=lambda:1000);p=r.preview();s.trace=[]
  with ceiling.scope(ceiling.parse(mode)):
   try:rc=r.run(p['token'],p['plan_sha'],explicit_event=True);b=rc['body'];assert typed.verify(K,g,rc,1000);out={'search_state':b['search_state'],'criteria':b['criteria'],'attempts':b['attempts'],'truth':b['truth_verified'],'current':b['current_verified']}
   except ceiling.Blocked:out={'state':'local_held'}
  return {'id':name,**out,'trace':list(s.trace)}
 try:
  with patch.multiple(web_search,PinnedHTTPS=transport,pinned_ip=lambda h:'93.184.216.34'),patch.multiple(public_web,PinnedHTTPS=transport,pinned_ip=lambda h:'93.184.216.34'):
   raw=links([URLS[-1]]);s.fault=Fault('partial_search',200,(('Content-Type','text/html'),('Content-Length',str(len(raw)+10))),raw);v=source(64);s.fallback['valid.example.org']=Fault('valid',200,(('Content-Type','text/html'),length(v)),v);rows.append(call('partial_search'))
   public_web.HOST_COOLDOWN.clear();raw=links(URLS);s.fault=Fault('search',200,(('Content-Type','text/html'),length(raw)),raw);s.fallback.update({'rate.example.org':Fault('429',429,(('Retry-After','120'),length(v)),v),'www.rate.example.org':Fault('alias_should_not_read',200,(('Content-Type','text/html'),length(v)),v),'redirect.example.org':Fault('redirect',302,(('Location','https://outside.example.org/escape'),length(v)),v),'trunc.example.org':Fault('trunc',200,(('Content-Type','text/html'),('Content-Length',str(len(source(999))+10))),source(999))});rows.append(call('mixed_sources'))
   rows.append(call('local_only','local_only'))
 finally:public_web.HOST_COOLDOWN.clear();s.shutdown();s.server_close();t.join()
 return rows
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
