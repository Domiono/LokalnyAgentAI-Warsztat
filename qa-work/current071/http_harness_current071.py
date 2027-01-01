"""Independent actual HTTP smoke of exact browser fixture server/trace/receipt helpers.
No Chromium or DPAPI claim on Linux; actual browser/DPAPI remain required.
"""
import tempfile,os,json
from pathlib import Path
from browser_current_native071 import server,stop,reads,history,checkpoint_count,read_status,BODY,BAD,api,READ,CRIT
from fixtures070 import files
from test_gui_http070 import stream
with tempfile.TemporaryDirectory() as td:
 w=Path(td);root=w/'project';root.mkdir();original=files()
 for n,b in original.items():(root/n).write_bytes(b)
 db=w/'h.sqlite';trace=w/'trace.txt';key=os.urandom(32);p,url=server(root,db,trace,key,False)
 try:
  assert api(url,'pilot070_read_enable',{'confirmation':True})[0]==200
  h0=history(db);assert api(url,'pilot070_read_prepare_current',{'criteria_body':BAD})[0]==400 and history(db)==h0 and reads(trace)==[]
  code,v=api(url,'pilot070_read_prepare_current',{'criteria_body':BODY});assert code==200 and v['source_read'] is False and '400 × 220' in v['preview'] and history(db)[-1][1:3]==('user',BODY) and checkpoint_count(db)==0 and reads(trace)==[]
  result=stream(url,{'op':'select','token':v['token'],'confirmation':True})[-1]['result'];assert result['status']=='verified' and result['criterion_met'] and result['verified_count']==2
  r=read_status(url);assert {k:result[k] for k in r}==r;h=history(db);a=json.loads(h[-1][3]);assert a['receipt_sha']==r['receipt_sha'] and set(reads(trace))=={'Logo.png'}
 finally:stop(p)
 p,url=server(root,db,trace,key,False)
 try:
  assert read_status(url)==r and history(db)==h
  result=stream(url,{'op':'resume','confirmation':True})[-1]['result'];assert {k:result[k] for k in r}==r and history(db)==h
  count=len(reads(trace));code,x=api(url,'pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT});assert code==200 and len(reads(trace))==count
  old=stream(url,{'op':'select','token':x['token'],'confirmation':True})[-1]['result'];assert old['status']=='verified' and old['verified_count']==6 and old['criterion_met'] is False and set(reads(trace)[count:])==set(original)
 finally:stop(p)
 assert {f.name:f.read_bytes() for f in root.iterdir()}==original
 print('PASS actual loopback fixture server/trace, mixed body held, preview zero reads, exact two receipts, restart/replay same, legacy6, source exact; no Chromium/DPAPI claim')
