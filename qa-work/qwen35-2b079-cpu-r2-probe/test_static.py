"""Actual no-model local AF_UNIX transport and archive mutation checks."""
import http.server,io,json,os,pathlib,socketserver,sys,tarfile,tempfile,threading
sys.path.insert(0,str(pathlib.Path(__file__).parent))
import provision,offline_run,score,api_fixture_test
from namespace_preflight import selftest as route_selftest
def tar(path,names):
 with tarfile.open(path,'w:gz') as t:
  for name,kind,value in names:
   i=tarfile.TarInfo(name)
   if kind=='symlink':i.type=tarfile.SYMTYPE;i.linkname=value;t.addfile(i)
   else:i.size=len(value);i.mode=0o755;t.addfile(i,io.BytesIO(value))
def run(archive_only=False):
 provision.selftest();offline_run.selftest();score.selftest();route_selftest();api_fixture_test.selftest()
 with tempfile.TemporaryDirectory(prefix='u-',dir=pathlib.Path(__file__).resolve().parent) as tmp:
  root=pathlib.Path(tmp);assert root.resolve()==root
  a=root/'good.tar.gz';tar(a,[('safe/server','file',b'x'),('safe/lib.so.0','file',b'y'),('safe/lib.so','symlink','lib.so.0')]);count,total=provision.extract(a,root/'good');assert count==3 and total==2 and (root/'good/safe/lib.so').read_bytes()==b'y'
  for idx,n in enumerate([[('../bad','file',b'x')],[('same','file',b'x'),('same','file',b'y')],[('link','symlink','../escape')],[('link','symlink','missing')]]):
   a=root/f'bad{idx}.tar.gz';tar(a,n)
   try:provision.extract(a,root/f'out{idx}')
   except (ValueError,AssertionError,FileNotFoundError):pass
   else:raise AssertionError('unsafe tar passed')
  if archive_only:
   print('PASS archive extraction and 4 traversal/link/duplicate controls; socket not attempted in archive-only mode');return
  offline_run.ROOT=root;path=root/'mock.sock';assert len(os.fsencode(path))<100;observed=[]
  class Handler(http.server.BaseHTTPRequestHandler):
   def do_POST(self):
    n=int(self.headers['Content-Length']);b=json.loads(self.rfile.read(n));observed.append((self.path,b));out=json.dumps({'fake':True}).encode();self.send_response(200);self.send_header('Content-Length',str(len(out)));self.end_headers();self.wfile.write(out)
   def log_message(self,*a):pass
  server=socketserver.UnixStreamServer(str(path),Handler);server.timeout=2
  thread=threading.Thread(target=server.handle_request);thread.start()
  try:
   body={'synthetic':True};result=offline_run.request(path,'POST','/v1/chat/completions',body,timeout=2);assert result==(200,{'fake':True}) and observed==[('/v1/chat/completions',body)]
   try:offline_run.request(path,'POST','/unapproved',{},timeout=1)
   except AssertionError:pass
   else:raise AssertionError('invalid endpoint')
  finally:thread.join(timeout=3);assert not thread.is_alive();server.server_close()
 print('PASS actual synthetic Unix HTTP one body, endpoint deny, exact archive extraction and 4 traversal/link/duplicate controls; no real runtime/model/inference/network')
if __name__=='__main__':
 if sys.argv[1:]==['archive-only']:run(True)
 else:
  assert len(sys.argv)==3;provision.isolated(sys.argv[1],int(sys.argv[2]));run(False)
