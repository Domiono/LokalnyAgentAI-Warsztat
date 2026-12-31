"""Frozen synthetic transport corpus: actual HTTP loopback only, no DNS/remote calls."""
import unittest,threading,zlib,http.client
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from unittest.mock import patch
from urllib.parse import urlsplit
import public_discovery070 as d,public_web,docs_discovery,research,direct_compare055
from coordinator070 import Criterion
from public_evidence070 import digest,mac
PYROOT='https://docs.python.org/3/'
GROOT='https://docs.godotengine.org/en/stable/'
HDR=b'# Sphinx inventory version 2\n# Project: test\n# Version: 1\n# The remainder of this file is compressed using zlib.\n'
def inv(*rows):return HDR+zlib.compress(('\n'.join(rows)+'\n').encode())
def page(s):return ('<html><body><main><p>'+s+'</p></main></body></html>').encode()
DATA={
 ('docs.python.org','/3/objects.inv'):('application/octet-stream',inv('pathlib.PurePath py:class 1 library/pathlib.html#pathlib.PurePath -','bogus.PurePath py:class 1 https://invalid.example.org/poison.html#x -','itertools.pairwise py:function 1 library/itertools.html#itertools.pairwise -','doc std:doc 1 library/unrelated.html Other')),
 ('docs.godotengine.org','/en/stable/objects.inv'):('application/octet-stream',inv('classes/class_navigationagent3d std:doc 1 classes/class_navigationagent3d.html NavigationAgent3D','unrelated std:doc 1 classes/decoy.html Not related')),
 ('docs.python.org','/3/library/pathlib.html'):('text/html',page('PurePath has a captured illustrative declaration about path handling.')),
 ('docs.python.org','/3/library/itertools.html'):('text/html',page('pairwise is listed but not the requested condition.')),
 ('docs.godotengine.org','/en/stable/classes/class_navigationagent3d.html'):('text/html',page('NavigationAgent3D has an illustrative capture about route selection.')),
 ('html.duckduckgo.com','/html/'):('text/html',b'<html><body><a class="result__a" href="https://docs.python.org/3/library/itertools.html">already read</a><a class="result__a" href="https://other.example.org/reference.html">alternate evidence</a><a class="result__a" href="https://hidden.example.org/decoy.html">hidden evidence</a></body></html>'),
 ('other.example.org','/reference.html'):('text/html',page('An illustrative pairwise condition appears here.')),
 ('hidden.example.org','/decoy.html'):('text/html',b'<html><head><title>unseen requirement</title></head><body><main><script>unseen requirement</script><p hidden>unseen requirement</p><p>Unrelated visible body.</p></main></body></html>')
}
class Case(unittest.TestCase):
 def setUp(self):
    self.trace=[];trace=self.trace
    class Handler(BaseHTTPRequestHandler):
     def do_GET(me):
      host=me.headers.get('Host');path=urlsplit(me.path).path;trace.append((host,path,me.path))
      data=DATA.get((host,path))
      if not data:me.send_error(404);return
      c,b=data;me.send_response(200);me.send_header('Content-Type',c);me.send_header('Content-Length',str(len(b)));me.end_headers();me.wfile.write(b)
     def log_message(self,*a):pass
    self.server=ThreadingHTTPServer(('127.0.0.1',0),Handler)
    self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
    port=self.server.server_port
    def connect(host,ip,timeout):
     original=http.client.HTTPConnection('127.0.0.1',port,timeout)
     def req(method,path,headers):
      original.putrequest(method,path,skip_host=True,skip_accept_encoding=True);original.putheader('Host',host)
      for k,v in headers.items():original.putheader(k,v)
      original.endheaders()
     original.request=req
     return original
    self.patch=patch.multiple(public_web,PinnedHTTPS=connect,pinned_ip=lambda h:'93.184.216.34');self.patch.start()
    # web_search imports transport names directly.
    self.patch2=patch.multiple(d.web_search,PinnedHTTPS=connect,pinned_ip=lambda h:'93.184.216.34');self.patch2.start()
    docs_discovery._CACHE.clear()
 def tearDown(self):
    self.patch2.stop();self.patch.stop();self.server.shutdown();self.server.server_close();self.thread.join()
 def make(self,q,criteria,active=lambda _:True):
    p=d.Plan('public-fixture',1,1,q,research.query(q),'natural',tuple(Criterion(f'c{i}','literal',(x,)) for i,x in enumerate(criteria,1)),True)
    self.assertIsNone(direct_compare055.requested(q))
    return d.Discovery(b'x'*32,p,active,enabled=True)
 def test_01_symbol_python(self):
    g=self.make('Jak działa Python pathlib PurePath?',['PurePath'])
    r=g.run(explicit_event=True)['body'];self.assertEqual(r['completion'],'observed_context_only')
    self.assertEqual([x['state'] for x in r['criteria']],['observed_context_only'])
    self.assertFalse(r['truth_verified']);self.assertEqual([x[1] for x in self.trace],['/3/objects.inv','/3/library/pathlib.html'])
    self.assertEqual(r['criteria'][0]['evidence'][0]['url'],PYROOT+'library/pathlib.html')
    old=docs_discovery.inventory(PYROOT,DATA[('docs.python.org','/3/objects.inv')][1]);self.assertEqual(docs_discovery.select(old,'python pathlib purepath'),[])
 def test_02_symbol_godot(self):
    g=self.make('Jak działa Godot NavigationAgent3D?',['NavigationAgent3D'])
    r=g.run(explicit_event=True)['body'];self.assertEqual(r['completion'],'observed_context_only');self.assertEqual(len(self.trace),2)
    old=docs_discovery.inventory(GROOT,DATA[('docs.godotengine.org','/en/stable/objects.inv')][1]);self.assertEqual(docs_discovery.select(old,'godot navigationagent3d'),[])
 def test_03_missing_refinement(self):
    g=self.make('Jak działa Python itertools pairwise?',['pairwise','illustrative pairwise condition','unseen requirement'])
    r=g.run(explicit_event=True);b=r['body'];self.assertEqual(b['completion'],'missing_criteria');self.assertEqual(b['providers'],['official_docs','general'])
    self.assertEqual([x['state'] for x in b['criteria']],['observed_context_only','observed_context_only','unknown'])
    self.assertEqual(sum(p=='/3/library/itertools.html' for _,p,_ in self.trace),1)
    self.assertEqual(sum(p=='/reference.html' for _,p,_ in self.trace),1)
    self.assertEqual(r['mac'],mac(b'x'*32,{'purpose':'public_discovery070','result':b}))
    self.assertNotIn('invalid.example.org',[h for h,_,_ in self.trace])
    with self.assertRaises(ValueError):g.run(explicit_event=True)
 def test_04_stale_and_private(self):
    with self.assertRaises(ValueError):self.make('Jak działa Python pathlib PurePath?',['PurePath'],active=lambda _:False).run(explicit_event=True)
    with self.assertRaises(ValueError):self.make('Jak działa mój Python pathlib PurePath?',['PurePath'])
    self.assertEqual(self.trace,[])
 def test_05_cancel_resume_missing_only(self):
    g=self.make('Jak działa Python itertools pairwise?',['illustrative pairwise condition'])
    flag=[False]
    r=g.run(explicit_event=True,cancelled=lambda:flag[0],progress=lambda e:flag.__setitem__(0,e['state']=='body_captured'))
    self.assertEqual(r['body']['phase'],'paused');self.assertEqual(len(r['body']['source_receipts']),1)
    self.assertEqual(len(self.trace),2)
    prior=r['body']['source_receipts'][0]
    flag[0]=False
    r=g.resume(explicit_event=True,cancelled=lambda:flag[0]);self.assertEqual(r['body']['phase'],'finished')
    self.assertEqual(r['body']['source_receipts'][0],prior)
    self.assertEqual(r['body']['completion'],'observed_context_only')
    self.assertEqual(sum(p=='/3/library/itertools.html' for _,p,_ in self.trace),1)
    self.assertEqual(sum(p=='/reference.html' for _,p,_ in self.trace),1)
    with self.assertRaises(ValueError):g.resume(explicit_event=True)
if __name__=='__main__':unittest.main()
