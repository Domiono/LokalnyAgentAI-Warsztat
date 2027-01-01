import os,sys,subprocess,tempfile,shutil,json,urllib.request,urllib.error,hashlib,base64,re
from pathlib import Path
from test_state071 import A
from gui import PAGE
D=Path(__file__).parent
# Syntax check exact real script; separate browser execution remains pending.
script=re.search(r'<script nonce="NONCE">([\s\S]*?)</script>',PAGE).group(1)
with tempfile.TemporaryDirectory() as td:
 root=Path(td)/'project';root.mkdir();(root/'keep.txt').write_bytes(b'preserved')
 test=Path(td)/'page.js';test.write_text(script);subprocess.run([shutil.which('node'),'--check',str(test)],check=True)
 child="""
import sys
from pathlib import Path
from launch import managed_gui_state
from gui import PhotoOnlyModel,serve
import geometry_gui070 as g
from geometry_desktop_review070 import file_sha
s=managed_gui_state(PhotoOnlyModel(),Path(sys.argv[1]),sys.argv[2],False)
node=Path(sys.argv[3]).resolve()
g.install_runtime(s,node,file_sha(node),Path(sys.argv[4]).resolve())
s._geometry070_fixture_idle=lambda:True
serve(s,no_browser=True)
"""
 proc=subprocess.Popen([sys.executable,'-u','-c',child,str(root),str(Path(td)/'db.sqlite'),shutil.which('node'),sys.argv[1]],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=os.environ)
 try:
  url=proc.stdout.readline().decode().strip().split()[-1];base,token=url.split('#')
  def api(name,data,status=200,auth=True):
   h={'Content-Type':'application/json'}
   if auth:h['X-Agent-Token']=token
   r=urllib.request.Request(base+'api/pilot070_geometry_'+name,json.dumps(data).encode(),headers=h)
   try:
    with urllib.request.urlopen(r,timeout=30) as f:actual=f.status;res=json.loads(f.read())
   except urllib.error.HTTPError as e:actual=e.code;res=json.loads(e.read())
   assert actual==status,(actual,res);return res
  api('status',{},403,False);assert api('status',{})=={'available':True,'enabled':False}
  api('enable',{'confirmation':True});d=api('prepare',{'form':A});assert d['saved'] is False
  r=api('select',{'token':d['token'],'confirmation':True});assert r['assembly'] and len(r['assembly_parts'])==3
  api('revise',{'token':d['token'],'name':'holder_b','material':[90,40,20,0,50],'pivot_cm':[1,1,0],'confirmation':True},400)
  d2=api('revise',{'token':r['token'],'name':'holder_b','material':[90,40,20,0,50],'pivot_cm':[1,1,0],'confirmation':True})
  rr=api('select',{'token':d2['token'],'confirmation':True});assert rr['sha']==hashlib.sha256((D/'double_holder_revision.glb').read_bytes()).hexdigest()
  api('export',{'token':r['token'],'sha':r['sha'],'confirmation':True},400)
  saved=api('export',{'token':rr['token'],'sha':rr['sha'],'confirmation':True});assert base64.b64decode(saved['glb64'])==(D/'double_holder_revision.glb').read_bytes()
  api('export',{'token':rr['token'],'sha':rr['sha'],'confirmation':True},400)
  api('disable',{'confirmation':True});assert api('status',{})=={'available':True,'enabled':False}
  assert (root/'keep.txt').read_bytes()==b'preserved' and len(list(root.iterdir()))==1
  print('PASS actual authenticated localhost HTTP assembly/revision/export, old token/duplicate/missing auth held, exact output, default off and JS syntax; actual visual browser execution remains HOLD')
 finally:proc.terminate();proc.communicate(timeout=10)
