"""Real process restart helper for existing synthetic checkpoint fixture."""
import os,subprocess,sys,sqlite3,json
from pathlib import Path
from research_checkpoint_fixture068 import *
SERVER=r'''
import time,os
from pathlib import Path
import gui,web_search,public_web,research_stop059,research_checkpoint_fixture068 as f
gui.public_status=lambda:True
signals=Path(os.environ["BOB_QA_SIGNALS"]);queries=[];reads=[]
restart=os.environ["BOB_QA_RESTART"]=="1"
def search(q):
 queries.append(q)
 if restart:raise AssertionError("Unexpected search after restart")
 return f.search(q)
def read(u):
 reads.append(u)
 if restart:raise AssertionError("Unexpected read after restart")
 if u==f.URLS[1]:
  (signals/"second").touch()
  until=time.monotonic()+25
  while time.monotonic()<until:
   research_stop059.check();time.sleep(.025)
  raise AssertionError("Stop was not observed")
 return f.read(u)
web_search.search=search;public_web.read_url=read;gui.main()
assert queries==([] if restart else [f.QUERY]) and reads==([] if restart else f.URLS),(queries,reads)
'''
def start(td,restart=False):
 d=Path(td);env={**os.environ,"HOME":str(d),"USERPROFILE":str(d),"BOB_QA_SIGNALS":str(d),"BOB_QA_RESTART":"1" if restart else "0"}
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",str(d),"--port","18081","--memory",str(d/"memory.sqlite"),"--no-browser","--photo-only"],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:return p,p.stdout.readline().strip().split("adres: ",1)[1]
 except BaseException:p.terminate();p.wait(timeout=10);raise
def finish(p):
 out,err=p.communicate(timeout=10);assert p.returncode==0,(out,err)
def history(td):
 db=sqlite3.connect(Path(td)/"memory.sqlite")
 try:
  return db.execute("SELECT m.id,m.role,m.content,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id").fetchall()
 finally:db.close()
def checkpoint(td):
 rows=history(td);a=json.loads(rows[-1][3]) if rows and rows[-1][3] else {}
 assert a["interrupted_public068"] is True and a["sources"]==URLS[:1] and BODY[0] in rows[-1][2] and BODY[1] not in rows[-1][2]
 return rows,a
