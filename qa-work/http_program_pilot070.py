import os,tempfile,json,zipfile,io,subprocess
from pathlib import Path
from browser_program_pilot070 import server,stop,api
from urllib.request import urlopen
def main():
 with tempfile.TemporaryDirectory() as td:
  t=Path(td);root=t/'project';root.mkdir();(root/'original.txt').write_bytes(b'untouched');db=t/'memory.db';key=os.urandom(32)
  p,url=server(root,db,key,False)
  try:
   with urlopen(url.split('#')[0]) as r:
    page=r.read().decode();assert 'id="pg070"' in page and 'PROGRAM_PILOT_PANEL070' not in page
   import re
   js=re.findall(r'<script[^>]*>(.*?)</script>',page,re.S);assert js
   for i,x in enumerate(js):
    script=t/f'{i}.js';script.write_text(x,encoding='utf-8');subprocess.run(['node','--check',str(script)],check=True)
   def action(name,data={}):
    code,raw=api(url,'pilot070_program_'+name,data);assert code==200,(code,raw);return json.loads(raw)
   assert api(url,'pilot070_program_status',{},False)[0]==403
   assert not action('status')['enabled'];action('enable',{'confirmation':True})
   goal='Oblicz dystans według liczby zmian i trasy.'
   assert action('prepare',{'objective':goal})['status']=='clarify'
   form={'title':'Dystans dostaw','inputs':[{'label':'Zmiany','min':'1','max':'30','integer':True},{'label':'Trasa','min':'0','max':'500','integer':False}],'operations':[{'label':'Dystans','left':'p1','right':'p2','operator':'*','yes':'','no':''}],'outputs':['r1']}
   d=action('manual',{'objective':goal,'form':form});assert 'Dystans = Zmiany*Trasa' in d['preview']
   e=action('select',{'token':d['token'],'graph_sha':d['graph_sha'],'confirmation':True});assert not action('status')['saved']
   k=action('keep',{'token':e['token'],'source_sha':e['source_sha'],'confirmation':True})
   code,raw=api(url,'pilot070_program_download',{'id':k['id']});assert code==200
   from flow_program070 import source_goal
   assert source_goal(raw)['title']=='Dystans dostaw'
   assert api(url,'pilot070_program_keep',{'token':e['token'],'source_sha':e['source_sha'],'confirmation':True})[0]!=200
  finally:stop(p)
  p,url=server(root,db,key,False)
  try:assert api(url,'pilot070_program_download',{'id':k['id']})==(200,raw)
  finally:stop(p)
  assert (root/'original.txt').read_bytes()==b'untouched'
  print('PASS actual HTTP default off/auth, rendered CSP script syntax, manual preview/select/keep, exact ZIP/restart and replay hold.')
if __name__=='__main__':main()
