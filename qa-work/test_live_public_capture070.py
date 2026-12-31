"""One fixed, actual public official-document proof. No private data, no search or model.
Reports only source URL, digest, body count and historical evidence, not copied text.
"""
import hashlib,json,secrets,sys,time
import public_web
from public_evidence070 import Capture,CaptureAuthority,ReuseAuthority,capture,reuse,span,digest
URLS=('https://www.sqlite.org/lang_transaction.html','https://docs.python.org/3.12/library/sqlite3.html')
Q='Fixed public SQLite transaction documentation check';TOPIC='SQLite transaction documentation';SCOPE='synthetic-public-live070'

def main():
 if sys.argv[1:]!=['--live-public-capture-smoke']:raise SystemExit('Explicit opt-in required')
 obs=[];report=[]
 for url in URLS:
  try:
   blocks=[]
   def receive(final,raw,content_type,extracted):
    assert final==url and isinstance(raw,bytes) and raw and content_type.lower().startswith('text/html');blocks.append(Capture(url,final,raw))
   public_web.read_url(url,capture_html=receive)
   assert len(blocks)==1;obs.append(blocks[0]);report.append({'url':url,'state':'actual_body','sha256':hashlib.sha256(blocks[0].raw).hexdigest()})
  except Exception as e:report.append({'url':url,'state':'unverified','reason':public_web.issue(e)})
 if len(obs)!=2:
  print(json.dumps({'actual_source_attempts':report,'verified':False},ensure_ascii=False));print('LIVE_UNVERIFIED: two actual public source bodies not confirmed');return 2
 key=secrets.token_bytes(32);now=int(time.time()*1000)
 try:
  receipt=capture(key,CaptureAuthority(SCOPE,Q,TOPIC,URLS,True),obs,now)
  refs=[]
  for i,s in enumerate(receipt['body']['sources']):
   # Select an actual visible transaction-related row from each independent source.
   rows=[(ri,row) for ri,row in enumerate(s['rows']) if 'transaction' in row.casefold()]
   if not rows:raise ValueError('topic row not confirmed')
   ri,row=rows[0];refs.append(span(receipt,i,ri,0,len(row)));report[i]['visible_body_count']=len(s['rows']);report[i]['selected_span_sha']=refs[-1]['span_sha']
  view=reuse(key,ReuseAuthority(SCOPE,TOPIC,'Check captured evidence',digest(receipt),False,True),receipt,refs,now+1)
  assert view['truth_verified'] is False and len(view['items'])==2 and len({x['url'] for x in view['items']})==2
 except Exception as e:
  print(json.dumps({'actual_source_attempts':report,'verified':False,'reason':public_web.issue(e)},ensure_ascii=False));print('LIVE_UNVERIFIED: two current actual body spans not independently confirmed');return 2
 print(json.dumps({'actual_source_attempts':report,'verified':True,'truth_verified':False},ensure_ascii=False));print('PASS actual two public official HTML captures with exact signed historical evidence; not factual truth/currentness');return 0
if __name__=='__main__':raise SystemExit(main())
