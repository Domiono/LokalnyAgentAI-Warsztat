"""Actual authenticated HTTP/SQLite method pilot fixture. Windows DPAPI or explicitly synthetic Linux QA."""
import os,sys,tempfile,sqlite3,json
from pathlib import Path
from contextlib import closing
from test_native_methods_windows070 import seed,server,bankrow,wav
from test_gui_browser070 import api,stop
from test_gui_http070 import stream

def prepare(url,names):
 a,b,c=names
 read=f'Podaj liczbę kanałów {a}, a w {b} rozdzielczość i liczbę kolumn {c}.'
 crit=f'Czy te wyniki spełniają warunki: {a} ma dokładnie 1 kanał i {b} ma dokładnie 400 x 220 i {c} ma dokładnie 2 kolumny?'
 status,p=api(url,'pilot070_read_prepare',{'read_goal':read,'criteria_goal':crit})
 assert status==200 and p['source_read'] is False,(status,p)
 return p
def run(url,p):
 rows=stream(url,{'op':'select','token':p['token'],'confirmation':True});r=rows[-1]['result'];assert r['status']=='verified' and r['verified_count']==6;return r
def main():
 qa=os.getenv('BOB_METHOD_QA_LINUX')=='1';assert sys.platform=='win32' or qa
 with tempfile.TemporaryDirectory() as td:
  w=Path(td).resolve(strict=True);root=w/'project';root.mkdir();app=w/'app';app.mkdir();orig=seed(root);db=w/'chat.sqlite';key=os.urandom(32)
  bdb=app/'LocalAgentAI'/'private-agent070'/'experience.sqlite';one=('Glos.wav','Widok.png','Rejestr.csv');two=('Echo.wav','Kadr.png','Wiersze.csv')
  p,url=server(root,db,app,key,qa)
  try:
   assert api(url,'experience070_status',{},False)[0]==403
   assert api(url,'experience070_status',{})==(200,{'state':'disabled'}) and not bdb.exists()
   observed=api(url,'pilot070_read_enable',{'confirmation':True});assert observed==(200,{'enabled':True}),('pilot opt-in HTTP',observed)
   r=run(url,prepare(url,one));assert 'Warunki: 3 spełnionych, 0 niespełnionych.' in r['answer']
   assert api(url,'experience070_enable',{'confirmation':True})==(200,{'enabled':True,'state':'enabled'})
   _,m=api(url,'experience070_offer',{});assert m['state']=='confirm'
   t=m['challenge'];assert api(url,'experience070_learn',{'challenge':t,'confirmation':False})[0]==400
   (root/'Glos.wav').write_bytes(wav(22050,1))
   status,x=api(url,'experience070_learn',{'challenge':t,'confirmation':True});assert status==200 and x['receipt_id'] is None,(status,x)
   assert bankrow(bdb) is None
   (root/'Glos.wav').write_bytes(orig['Glos.wav'])
   _,m=api(url,'experience070_offer',{});t=m['challenge']
   _,x=api(url,'experience070_learn',{'challenge':t,'confirmation':True});rid=x['receipt_id'];assert rid
   assert api(url,'experience070_learn',{'challenge':t,'confirmation':True})==(200,{'receipt_id':None})
   raw=bankrow(bdb)[0];assert all(n not in raw for n in orig) and bankrow(db) is None
  finally:stop(p)
  p,url=server(root,db,app,key,qa)
  try:
   _,m=api(url,'experience070_list',{});assert m['rows'][0]['id']==rid and m['rows'][0]['status']=='active'
   second=prepare(url,two);_,m=api(url,'experience070_suggest',{});assert m['state']=='advisory_only' and m['receipt_id']==rid
   assert bankrow(bdb)[0]==raw
   assert api(url,'experience070_select',{'challenge':m['challenge'],'confirmation':True})==(200,{'advisory_selected':True})
   orig['Echo.wav']=wav(22050,2);(root/'Echo.wav').write_bytes(orig['Echo.wav'])
   r=run(url,second);assert '22050 Hz' in r['answer'] and 'Warunki: 1 spełnionych, 2 niespełnionych.' in r['answer']
   _,m=api(url,'experience070_list',{});_,x=api(url,'experience070_manage',{'challenge':m['challenge'],'id':rid,'action':'revoke','confirmation':True});assert x['changed']
   prepare(url,two);assert api(url,'experience070_suggest',{})==(200,{'state':'none'})
   assert api(url,'pilot070_read_discard',{'confirmation':True})==(200,{'status':'discarded'})
  finally:stop(p)
  with closing(sqlite3.connect(bdb)) as con:con.execute("UPDATE key_state SET envelope=? WHERE id=1",(b'bad synthetic ciphertext',));con.commit()
  p,url=server(root,db,app,key,qa)
  try:
   assert api(url,'experience070_status',{})==(200,{'state':'unavailable'})
   assert api(url,'experience070_list',{})==(200,{'state':'unavailable','rows':[]})
   assert api(url,'experience070_erase',{'confirmation':True})==(200,{'state':'disabled','erased':True})
   assert bankrow(bdb) is None
   assert 'Warunki: 3 spełnionych, 0 niespełnionych.' in run(url,prepare(url,one))['answer']
   assert {x.name:x.read_bytes() for x in root.iterdir()}==orig and bankrow(db) is None
  finally:stop(p)
  print(('PASS explicit synthetic Linux protector' if qa else 'PASS real Windows DPAPI')+' actual authenticated HTTP/State private bank consent/stale/restart/fresh advisory/revoke/lost key/erase; source and pilot intact',flush=True)
if __name__=='__main__':main()
