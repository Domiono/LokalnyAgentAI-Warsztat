"""Actual local synthetic HTTP for the exact proposed live probe, no public GET."""
import unittest,threading,zlib,http.client
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from unittest.mock import patch
import public_web,docs_discovery
import probe_live_targeted070 as p
HDR=b'# Sphinx inventory version 2\n# Project: test\n# Version: 1\n# The remainder of this file is compressed using zlib.\n'
def inv(fragment):return HDR+zlib.compress(('pathlib.PurePath py:class 1 library/pathlib.html#'+fragment+' -\n').encode())
def page(s):return ('<html><body><main>'+''.join('<p>Unrelated introduction number %d.</p>'%i for i in range(380))+s+'</main></body></html>').encode()
class Test(unittest.TestCase):
 def setUp(self):
    self.trace=[];trace=self.trace
    self.data={'/3/objects.inv':('application/octet-stream',inv(p.FRAGMENT)),'/3/library/pathlib.html':('text/html',page('<dl><dt id="pathlib.PurePath">class pathlib.PurePath</dt><dd><p>PurePath has a filesystem context in this synthetic declaration.</p></dd></dl>'))}
    data=self.data
    class Handler(BaseHTTPRequestHandler):
     def do_GET(me):
      host=me.headers.get('Host');trace.append((host,me.path))
      value=data.get(me.path) if host=='docs.python.org' else None
      if not value:me.send_error(404);return
      c,b=value;me.send_response(200);me.send_header('Content-Type',c);me.send_header('Content-Length',str(len(b)));me.end_headers();me.wfile.write(b)
     def log_message(self,*a):pass
    self.server=ThreadingHTTPServer(('127.0.0.1',0),Handler);self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start();port=self.server.server_port
    def connect(host,ip,timeout):
     original=http.client.HTTPConnection('127.0.0.1',port,timeout)
     def req(method,path,headers):
      original.putrequest(method,path,skip_host=True,skip_accept_encoding=True);original.putheader('Host',host)
      for k,v in headers.items():original.putheader(k,v)
      original.endheaders()
     original.request=req;return original
    self.patch=patch.multiple(public_web,PinnedHTTPS=connect,pinned_ip=lambda h:'93.184.216.34');self.patch.start();docs_discovery._CACHE.clear()
 def tearDown(self):
    self.patch.stop();self.server.shutdown();self.server.server_close();self.thread.join()
 def test_same_actual_body(self):
    r=p.run();self.assertEqual(r['targeted'],'captured_verified_observation');self.assertFalse(r['truth_verified']);self.assertTrue(r['same_raw_verified'])
    self.assertEqual([x['state'] for x in r['legacy']['criteria']],['unknown','unknown'])
    self.assertEqual([x['state'] for x in r['criteria']],['observed_context_only','observed_context_only'])
    self.assertEqual(self.trace,[('docs.python.org','/3/objects.inv'),('docs.python.org','/3/library/pathlib.html')])
 def test_wrong_fragment_holds_no_body(self):
    self.data['/3/objects.inv']=('application/octet-stream',inv('unapproved'))
    r=p.run();self.assertEqual(r['targeted'],'held');self.assertEqual(r['body'],'unavailable')
    self.assertEqual(self.trace,[('docs.python.org','/3/objects.inv')])
 def test_actual_hidden_unknown_holds(self):
    self.data['/3/library/pathlib.html']=('text/html',page('<section hidden id="pathlib.PurePath"><p>PurePath filesystem</p></section>'))
    r=p.run();self.assertEqual(r['body'],'captured');self.assertEqual(r['completion'],'missing_criteria');self.assertEqual(r['targeted'],'held');self.assertFalse(r['truth_verified'])
    self.assertEqual(len(self.trace),2)
if __name__=='__main__':unittest.main()
