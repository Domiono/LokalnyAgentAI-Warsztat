"""Actual local authenticated HTTP handler/stream synthetic integration; no native UI claim."""
import os,sys,tempfile,urllib.parse,http.client,subprocess,json,sqlite3
from pathlib import Path
from contextlib import closing
from fixtures070 import setup,READ,CRIT
from test_gui_browser070 import server,stop,api

def stream(url,data,abort=False):
 p=urllib.parse.urlsplit(url);c=http.client.HTTPConnection(p.hostname,p.port,timeout=20)
 c.request('POST','/api/pilot070_read_stream',body=json.dumps(data).encode(),headers={'Content-Type':'application/json','X-Agent-Token':p.fragment})
 r=c.getresponse();assert r.status==200
 rows=[]
 try:
  for line in r:
   e=json.loads(line);rows.append(e)
   if abort and e.get('progress',{}).get('id')=='s2' and e['progress']['event']=='started':
    # Close actual HTTP transport while the bounded read worker owns server.
    r.close();c.close();break
 finally:c.close()
 return rows

def main():
 with tempfile.TemporaryDirectory() as td:
  w=Path(td);root=w/'project';root.mkdir();orig=setup(root);db=w/'chat.sqlite';key=os.urandom(32)
  p,url=server(root,db,key)
  try:
   assert api(url,'pilot070_read_status',{},False)[0]==403
   status,row=api(url,'pilot070_read_status',{});assert status==200 and row=={'enabled':False,'retained':False}
   assert api(url,'pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT})[0]==400
   assert api(url,'pilot070_read_enable',{'confirmation':False})[0]==400
   assert api(url,'pilot070_read_enable',{'confirmation':True})==(200,{'enabled':True})
   status,preview=api(url,'pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT});assert status==200 and preview['source_read'] is False
   assert 'Warunek:' in preview['preview'] and preview['history'][-1]['role']=='user'
   with closing(sqlite3.connect(db)) as con:assert con.execute("SELECT COUNT(*) FROM chat_options WHERE name GLOB 'local_goal_pilot070_*'").fetchone()[0]==0
   invalid=stream(url,{'op':'select','token':preview['token'],'confirmation':False});assert len(invalid)==1 and 'error'in invalid[0]
   rows=stream(url,{'op':'select','token':preview['token'],'confirmation':True},abort=True)
   assert rows[-1]['progress']['id']=='s2' and rows[-1]['progress']['event']=='started'
   code,r=api(url,'pilot070_read_progress',{});assert code==200 and r['status']=='paused' and r['verified_count']>=1 and r['verified_count']<6,(code,r)
   print('PASS actual localhost authenticated default-off, explicit opt-in, exact preview before content read, unauthorized rejected, actual disconnect pauses running plan',flush=True)
  finally:stop(p)
  p,url=server(root,db,key)
  try:
   rows=stream(url,{'op':'resume','confirmation':True});assert rows[-1]['result']['status']=='verified',rows
   r=rows[-1]['result'];assert 'Warunki: 2 spełnionych, 1 niespełnionych.' in r['answer'] and r['verified_count']==6
   assert not any(e.get('progress',{}).get('id')=='s1' for e in rows)
   n=len(r['history']);replay=stream(url,{'op':'resume','confirmation':True})
   assert len(replay)==1 and len(replay[0]['result']['history'])==n
   assert api(url,'pilot070_read_disable',{'confirmation':True})==(200,{'enabled':False})
   old=stream(url,{'op':'resume','confirmation':True});assert len(old)==1 and 'error'in old[0]
   assert {x.name:x.read_bytes() for x in root.iterdir()}==orig
   print('PASS actual process restart and authenticated resume; six verified steps with 2/3 met, exact chat anchor/result, replay no duplicate, disable holds old scope; source unchanged',flush=True)
  finally:stop(p)
if __name__=='__main__':main()
