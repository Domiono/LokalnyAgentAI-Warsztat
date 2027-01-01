"""Actual Bob local authenticated State/HTTP; browser DOM requires a real browser."""
import os,tempfile,json,zipfile,io,subprocess,re
from pathlib import Path
from urllib.request import urlopen
from browser_program_pilot070 import server,stop,api
from browser_document_program071 import actual_runtime
import document_graph070 as graph
import document_program070 as doc
import program_backend071 as backend
def goal_form():
 return {'profile':'documents','title':'Odbiór serwisowy','inputs':[{'label':'Protokół','format':'docx'},{'label':'Tabela','format':'csv','separator':'semicolon'}],
 'operations':[{'op':'lines','input':'f1'},{'op':'filter_lines','input':'r1','literal':'pilne','match':'contains','case_sensitive':False},{'op':'take','input':'r2','limit':2},{'op':'count','input':'r2'},{'op':'where','input':'f2','column':'Stan','literal':'Oddany','match':'equals','case_sensitive':True},{'op':'columns','input':'r5','columns':['Sprzęt','Wartość']},{'op':'count','input':'r5'}],
 'outputs':[{'ref':'r3','label':'Pierwsze pilne','export':'txt'},{'ref':'r4','label':'Wszystkie pilne','export':'none'},{'ref':'r6','label':'Oddane','export':'csv'},{'ref':'r7','label':'Liczba oddanych','export':'none'}]}
def main():
 with tempfile.TemporaryDirectory() as d:
  work=Path(d).resolve();project=work/'project';project.mkdir();(project/'original.txt').write_bytes(b'untouched')
  db=work/'memory.db';key=os.urandom(32)
  p,url=server(project,db,key,False)
  try:
   with urlopen(url.split('#')[0]) as r:
    page=r.read().decode();assert 'id="pg-doc-form"' in page and 'id="pg-doc-toggle"' in page and 'PROGRAM_PILOT_PANEL070' not in page
   scripts=re.findall(r'<script[^>]*>(.*?)</script>',page,re.S);assert scripts
   for i,x in enumerate(scripts):
    f=work/f'script{i}.js';f.write_text(x,encoding='utf-8');subprocess.run(['node','--check',str(f)],check=True)
   print('PASS actual served document form HTML and all nonce script syntax; browser DOM not run in this fixture',flush=True)
   def action(n,d={}):
    code,raw=api(url,'pilot070_program_'+n,d);assert code==200,(n,code,raw);return json.loads(raw)
   assert api(url,'pilot070_program_status',{},False)[0]==403
   assert action('status')=={'enabled':False,'saved':[]}
   objective='Z protokołu wypisz pierwsze pilne usterki i policz wszystkie; z tabeli pokaż oddany sprzęt i wartość.'
   f=goal_form()
   assert api(url,'pilot070_program_manual',{'objective':objective,'form':f})[0]!=200
   assert action('enable',{'confirmation':True})['enabled']
   assert action('prepare',{'objective':objective})['status']=='clarify'
   def plan():return action('manual',{'objective':objective,'form':f})
   d=plan();assert d['status']=='advisory_only' and 'Wybierz kolumny „Sprzęt”, „Wartość”' in d['preview']
   assert 'osobny zapis CSV' in d['preview'] and 'bez nadpisywania wejścia' in d['preview']
   assert not action('status')['saved']
   bad=goal_form();bad['operations'][0]={'op':'exec','input':'f1'}
   assert api(url,'pilot070_program_manual',{'objective':objective,'form':bad})[0]!=200
   bad=goal_form();bad['operations'][1]['literal']='password=secret'
   assert api(url,'pilot070_program_manual',{'objective':objective,'form':bad})[0]!=200
   # Both rejected invalid requests preserve original exact signed owner.
   e=action('select',{'token':d['token'],'graph_sha':d['graph_sha'],'confirmation':True})
   assert e['status']=='awaiting_approval' and e['saved'] is False and e['executed'] is False
   assert not action('status')['saved']
   assert api(url,'pilot070_program_keep',{'token':e['token'],'source_sha':e['source_sha'],'confirmation':False})[0]!=200
   action('discard',{'token':e['token'],'confirmation':True})
   assert api(url,'pilot070_program_keep',{'token':e['token'],'source_sha':e['source_sha'],'confirmation':True})[0]!=200
   d=plan();e=action('select',{'token':d['token'],'graph_sha':d['graph_sha'],'confirmation':True})
   k=action('keep',{'token':e['token'],'source_sha':e['source_sha'],'confirmation':True})
   assert k['status']=='source_ready' and k['project_written'] is False and k['executed'] is False
   mid=k['id'];assert k['anchor']['kind']=='document_flow070'
   code,source=api(url,'pilot070_program_download',{'id':mid});assert code==200
   assert backend.valid_archive(source,k['anchor']);goal=graph.source_goal(source);assert goal['title']=='Odbiór serwisowy'
   with zipfile.ZipFile(io.BytesIO(source)) as z:
    assert set(z.namelist())==doc.NAMES
    assert all(not n.endswith(('.docx','.csv')) for n in z.namelist())
   assert api(url,'chat_archive',{'id':mid})[0]!=200
   assert api(url,'chat_app_archive069',{'id':mid,'apk':False})[0]!=200
   assert api(url,'pilot070_program_keep',{'token':e['token'],'source_sha':e['source_sha'],'confirmation':True})[0]!=200
   assert api(url,'pilot070_program_build',{'id':mid,'confirmation':False})[0]!=200
   code,built=api(url,'pilot070_program_build',{'id':mid,'confirmation':True});assert code==200,(code,built[:300])
   verified=doc.inspect_built(built,source);assert verified and verified[1]['permissions']==[] and verified[1]['test_key_ephemeral'] and not verified[1]['installed']
   actual_runtime(work,source,goal)
   print('PASS actual HTTP default-off/auth, explicit plan review/discard/keep, invalid/secret hold, exact receipt archive/download, generic bypass/replay/unauthorized build held and actual local SDK signed APK',flush=True)
  finally:stop(p)
  for root,k,expected in [(project,key,True),(project,os.urandom(32),False),(work/'other-project',key,False)]:
   root.mkdir(exist_ok=True)
   p,url=server(root,db,k,False)
   try:
    code,raw=api(url,'pilot070_program_download',{'id':mid})
    assert (code==200)==expected
    if expected:assert raw==source
   finally:stop(p)
  # Synthetic archive provenance corruption: a spoofed legacy anchor must not
  # bypass the actual private program receipt route.
  import sqlite3,contextlib
  with contextlib.closing(sqlite3.connect(db)) as conn:
   anchor=conn.execute('SELECT detail FROM chat_anchors WHERE message_id=?',(mid,)).fetchone()[0]
   proof=conn.execute('SELECT value FROM chat_options WHERE name=?',('flow_program_receipt070_'+str(mid),)).fetchone()[0]
   spoof=json.loads(anchor);spoof['kind']='docx_program069'
   with conn:conn.execute('UPDATE chat_anchors SET detail=? WHERE message_id=?',(json.dumps(spoof),mid))
  p,url=server(project,db,key,False)
  try:
   assert api(url,'pilot070_program_download',{'id':mid})[0]!=200
   assert api(url,'chat_archive',{'id':mid})[0]!=200
   assert api(url,'chat_app_archive069',{'id':mid,'apk':False})[0]!=200
  finally:stop(p)
  with contextlib.closing(sqlite3.connect(db)) as conn:
   with conn:
    conn.execute('UPDATE chat_anchors SET detail=? WHERE message_id=?',(anchor,mid))
    conn.execute('UPDATE chat_options SET value=? WHERE name=?',(proof[:-1]+'x','flow_program_receipt070_'+str(mid)))
  p,url=server(project,db,key,False)
  try:assert api(url,'pilot070_program_download',{'id':mid})[0]!=200
  finally:stop(p)
  print('PASS synthetic anchor-kind spoof and corrupted host receipt held; generic legacy archive route cannot bypass program receipt',flush=True)
  assert {x.name:x.read_bytes() for x in project.iterdir()}=={'original.txt':b'untouched'}
  print('PASS actual restart exact source receipt, wrong host key/project held; no project writes or install',flush=True)
if __name__=='__main__':main()
