"""Actual signed ReadPilot + separate SQLite experience via authenticated local HTTP.
Linux protector is existing synthetic QA fixture, not DPAPI/Keystore proof.
Only synthetic paths/results. Test inputs locked before candidate implementation.
"""
import contextlib,hashlib,json,os,tempfile
from pathlib import Path
from test_native_methods_windows070 import server,bankrow,wav,png
from test_gui_browser070 import api,stop
from test_gui_http070 import stream
B=Path(__file__).with_name('locked.json')
assert hashlib.sha256(B.read_bytes()).hexdigest()=='7ac2d509ab38f6c9ef780aab0fd0e0d4b355d06a8e34cb6ef9775e8ae841b115'
C=json.loads(B.read_text('utf-8'))
MODE=os.environ.get('REPEAT_MODE','baseline')
assert MODE in ('baseline','candidate')
qa=True

def prepare(url,x):
 return api(url,'pilot070_read_prepare',{'read_goal':x['read'],'criteria_goal':x['criteria']})
def run(url,m):
 rows=stream(url,{'op':'select','token':m['token'],'confirmation':True});r=rows[-1]['result']
 assert r['status']=='verified' and r['verified_count']==6,r
 return r
def offer(url):
 s,x=api(url,'experience070_offer',{});assert s==200 and x['state']=='confirm',x
 s,y=api(url,'experience070_learn',{'challenge':x['challenge'],'confirmation':True});assert s==200
 return y['receipt_id']
def listrows(bdb):
 raw=bankrow(bdb)[0]
 assert not any(n in raw for x in C['seed']+C['holdout'] for n in x['names'])
 return json.loads(raw)['payload']['rows']
with tempfile.TemporaryDirectory() as td:
 w=Path(td).resolve(strict=True);root=w/'project';root.mkdir();app=w/'app';app.mkdir();db=w/'chat.sqlite';key=os.urandom(32)
 expected={}
 for x in C['seed']+C['holdout']:
  a,b,c=x['names'];v=x['variant'];data=(wav(8000 if not v else 22050,1 if not v else 2),png(400,220) if not v else png(600,450),b'Nazwa,Cena\nA,1\n')
  for n,obj in zip((a,b,c),data):(root/n).write_bytes(obj);expected[n]=obj
 bdb=app/'LocalAgentAI'/'private-agent070'/'experience.sqlite'
 p,url=server(root,db,app,key,qa)
 try:
  assert api(url,'pilot070_read_enable',{'confirmation':True})==(200,{'enabled':True})
  assert api(url,'experience070_enable',{'confirmation':True})==(200,{'enabled':True,'state':'enabled'})
  ids=[]
  for x in C['seed']:
   s,m=prepare(url,x);assert s==200 and m['source_read'] is False,(x['id'],s,m)
   r=run(url,m);assert 'Warunki: 3 spełnionych, 0 niespełnionych.' in r['answer']
   rid=offer(url);assert rid;ids.append(rid)
  assert len(set(ids))==2
  rows=listrows(bdb)
  assert len(rows)==(2 if MODE=='baseline' else 1)
  print('TRAIN verified actual results',len(ids),'active equivalent receipts',len(rows),flush=True)
 finally:stop(p)
 p,url=server(root,db,app,key,qa)
 try:
  got={}
  for x in C['holdout']:
   s,m=prepare(url,x)
   if s!=200:got[x['id']]='hold';continue
   assert m['source_read'] is False
   s,v=api(url,'experience070_suggest',{});assert s==200
   got[x['id']]='advisory' if v['state']=='advisory_only' else 'none'
   if x['id']=='H2':
    new=wav(16000,2);(root/x['names'][0]).write_bytes(new);expected[x['names'][0]]=new
    if got[x['id']]=='advisory':
     assert api(url,'experience070_select',{'challenge':v['challenge'],'confirmation':True})==(200,{'advisory_selected':True})
    r=run(url,m);assert '16000 Hz' in r['answer'] and 'Warunki: 1 spełnionych, 2 niespełnionych.' in r['answer']
   else:assert api(url,'pilot070_read_discard',{'confirmation':True})==(200,{'status':'discarded'})
  print('HELDOUT',json.dumps(got,sort_keys=True),flush=True)
  match=sum(got[x['id']]==x['expected'] for x in C['holdout'])
  print('EXACT',match,'/',len(got),flush=True)
  assert got['H1']=='hold' and got['H3']=='none' and got['H5']=='hold',got
  if MODE=='candidate':
   assert match==len(got),got
   _,m=api(url,'experience070_list',{});assert len(m['rows'])==1 and m['rows'][0]['id']==ids[1]
   _,r=api(url,'experience070_manage',{'challenge':m['challenge'],'id':ids[1],'action':'revoke','confirmation':True});assert r['changed']
   s,m=prepare(url,C['holdout'][3]);assert s==200
   assert api(url,'experience070_suggest',{})==(200,{'state':'none'})
   r=run(url,m);assert 'Warunki: 3 spełnionych, 0 niespełnionych.' in r['answer']
   assert offer(url) is None
   print('REVOKED exact scoped method not revived by repeated teaching, fresh direct run unaffected',flush=True)
  assert {x.name:x.read_bytes() for x in root.iterdir()}==expected
  assert bankrow(db) is None
 finally:stop(p)
print('PASS',MODE,'actual signed HTTP/SQLite fresh reads and unchanged other sources',flush=True)
