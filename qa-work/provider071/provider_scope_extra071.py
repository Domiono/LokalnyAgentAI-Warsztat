"""Independent provider scope and unframed/truncated JSON probes; no new destinations."""
import json,threading
from unittest.mock import patch
import web_search,public_web
from provider_fault_probe071 import HTTP,Pinned
from provider_faults071 import Fault,BODY,WIKI,GITHUB,length,html
from http.server import ThreadingHTTPServer
BAD=json.dumps({'items':[{'private':False,'html_url':'https://foreign.example.org/guide','full_name':'example/public-example'},{'private':False,'html_url':'https://github.com/example/wrong','full_name':'example/public-example'},{'private':'false','html_url':'https://github.com/example/string','full_name':'example/string'},{'private':False,'html_url':'https://github.com/example/public-example','full_name':'example/public-example'}]}).encode()
UNFRAMED=Fault('unframed',200,html(),BODY)
BADJSON=Fault('json_truncated',200,(('Content-Type','application/json'),('Content-Length',str(len(WIKI)+10))),WIKI)
MIMESPOOF=Fault('json_wrong_mime',200,(('Content-Type','application/json-evil'),length(WIKI)),WIKI)
WRONGURL=Fault('github_scope',200,(('Content-Type','application/json'),length(BAD)),BAD)

def run():
 s=ThreadingHTTPServer(('127.0.0.1',0),HTTP);s.trace=[];s.fallback={};t=threading.Thread(target=s.serve_forever,daemon=True);t.start()
 def call(name,fn,*args):
  s.trace=[]
  try:r=fn(*args);out={'state':'received','urls':[x['url'] for x in r['links']]}
  except Exception as e:out={'state':'held','reason':type(e).__name__}
  return {'id':name,**out,'trace':list(s.trace)}
 try:
  with patch.multiple(web_search,PinnedHTTPS=lambda h,ip,timeout:Pinned(h,s.server_port),pinned_ip=lambda h:'93.184.216.34'):
   s.fault=UNFRAMED;a=call('unframed',web_search.general_html,'Publiczny artykul testowy')
   s.fallback['pl.wikipedia.org']=BADJSON;b=call('json_truncated',web_search.specialized,'wiki','Publiczny artykul testowy')
   s.fallback['pl.wikipedia.org']=MIMESPOOF;c=call('json_wrong_mime',web_search.specialized,'wiki','Publiczny artykul testowy')
   s.fallback['api.github.com']=WRONGURL;d=call('github_scope',web_search.specialized,'github','Publiczna dokumentacja Python')
   return [a,b,c,d]
 finally:s.shutdown();s.server_close();t.join()
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,indent=2))
