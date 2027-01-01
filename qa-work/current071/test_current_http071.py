"""Actual localhost authenticated page+State streaming, no browser claim."""
import pathlib,tempfile,os,urllib.request,re,subprocess
from fixtures070 import setup
from test_gui_browser070 import server,stop,api
from test_gui_http070 import stream
with tempfile.TemporaryDirectory() as td:
 p=pathlib.Path(td);root=p/'project';root.mkdir();original=setup(root);db=p/'h.sqlite';key=os.urandom(32)
 proc,url=server(root,db,key)
 try:
  with urllib.request.urlopen(url.split('#')[0]) as r:
   page=r.read().decode();assert 'id="pilot071-current"' in page and 'pilot070_read_prepare_current' in page
  scripts=re.findall(r'<script[^>]*>(.*?)</script>',page,re.S);assert scripts
  for i,s in enumerate(scripts):
   f=p/f'{i}.js';f.write_text(s);subprocess.run(['node','--check',str(f)],check=True)
  body='Logo.png ma dokładnie 400 x 220 pikseli'
  assert api(url,'pilot070_read_prepare_current',{'criteria_body':body},False)[0]==403
  assert api(url,'pilot070_read_prepare_current',{'criteria_body':body})[0]==400
  assert api(url,'pilot070_read_enable',{'confirmation':True})[0]==200
  code,v=api(url,'pilot070_read_prepare_current',{'criteria_body':body});assert code==200 and v['source_read'] is False
  assert v['history'][-1]['content']==body
  rows=stream(url,{'op':'select','token':v['token'],'confirmation':True})
  assert rows[-1]['result']['status']=='verified' and rows[-1]['result']['criterion_met'] is True
 finally:stop(proc)
 proc,url=server(root,db,key)
 try:assert api(url,'pilot070_read_progress',{})[1]['status']=='verified'
 finally:stop(proc)
 assert {x.name:x.read_bytes() for x in root.iterdir()}==original
print('PASS actual authenticated HTTP one-body preview, independent stream selection, restart, exact original source; page JS syntax PASS')
