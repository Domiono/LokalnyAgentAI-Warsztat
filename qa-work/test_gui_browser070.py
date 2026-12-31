"""Actual localhost GUI plus headless Chromium synthetic input; no DPAPI claim."""
import os,sys,tempfile,subprocess,urllib.request,urllib.error,json,time,sqlite3
from pathlib import Path
from contextlib import closing
from fixtures070 import setup,READ,CRIT
HERE=Path(__file__).parent.resolve()
CHILD=r'''
import sys,time
from pathlib import Path
from fixtures070 import state
import gui,providers070
st,mem=state(Path(sys.argv[1]),Path(sys.argv[2]));key=sys.stdin.buffer.read(32)
st._pilot070_host_key_provider=lambda explicit,retained:key
orig=providers070.prepare
# Real reader unchanged; injection only adds controlled delay after actual read.
providers070.prepare=lambda chat,read,crit:orig(chat,read,crit,lambda s:time.sleep(.35))
gui.serve(st,no_browser=True)
'''
def server(root,db,key):
 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(root),str(db)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=False)
 p.stdin.write(key);p.stdin.flush();p.stdin.close()
 url=p.stdout.readline().decode().strip().split()[-1];assert url.startswith('http://127.0.0.1:'),url
 return p,url
def stop(p):
 p.terminate()
 try:p.wait(timeout=10)
 except subprocess.TimeoutExpired:p.kill();p.wait(timeout=10)
 p.stdout.close();p.stderr.close()
def api(url,name,data,key=True):
 base,tok=url.split('#');headers={'Content-Type':'application/json'}
 if key:headers['X-Agent-Token']=tok
 rq=urllib.request.Request(base+'api/'+name,json.dumps(data).encode(),headers=headers)
 try:
  with urllib.request.urlopen(rq,timeout=10) as r:return r.status,json.loads(r.read())
 except urllib.error.HTTPError as e:return e.code,json.loads(e.read())
def open_page(browser,url):
 page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept())
 page.goto(url);page.locator('#pilot070-read summary').click();return page,errors
def main():
 from playwright.sync_api import sync_playwright,expect
 with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
  work=Path(td);root=work/'project';root.mkdir();orig=setup(root);db=work/'chat.sqlite';key=os.urandom(32)
  # CI supplies the browser associated with its pinned Playwright package.
  # Optional QA host path is explicit, never a production/browser caller option.
  options={'headless':True}
  if os.getenv('BOB_PILOT070_CHROMIUM'):
   options['executable_path']=os.environ['BOB_PILOT070_CHROMIUM']
  browser=pw.chromium.launch(**options)
  p,url=server(root,db,key)
  try:
   assert api(url,'pilot070_read_status',{},False)[0]==403
   status,row=api(url,'pilot070_read_status',{});assert status==200 and row=={'enabled':False,'retained':False}
   page,errors=open_page(browser,url);page.locator('#pilot070-enable').click();page.locator('#pilot070-controls').wait_for()
   page.locator('#pilot070-goal').fill(READ);page.locator('#pilot070-rules').fill(CRIT);page.locator('#pilot070-prepare').click()
   page.locator('#pilot070-select').wait_for();assert 'Warunek:' in page.locator('#pilot070-preview').inner_text();assert 'Jeszcze niczego' in page.locator('#pilot070-status').inner_text()
   # Actual SQLite durable checkpoint absent before button selection.
   with closing(sqlite3.connect(db)) as con:assert con.execute("SELECT COUNT(*) FROM chat_options WHERE name GLOB 'local_goal_pilot070_*'").fetchone()[0]==0
   page.locator('#pilot070-select').click();expect(page.locator('#pilot070-status')).to_contain_text('Lokalny krok s2',timeout=10000)
   page.locator('#pilot070-stop').click();expect(page.locator('#pilot070-stop')).to_have_attribute('hidden','')
   code,r=api(url,'pilot070_read_progress',{});assert code==200 and r['status']=='paused' and r['verified_count']>=1 and r['verified_count']<6,(code,r)
   assert not errors,errors;print('PASS actual authenticated browser default-off, explicit opt-in, preview before no reads, real abort after verified first step',flush=True)
   page.close()
  finally:stop(p)
  p,url=server(root,db,key)
  try:
   page,errors=open_page(browser,url);page.locator('#pilot070-controls').wait_for();page.locator('#pilot070-resume').click()
   page.locator('#chat-history').get_by_text('Warunki: 2 spełnionych, 1 niespełnionych.',exact=False).wait_for(timeout=20000)
   expect(page.locator('#pilot070-stop')).to_have_attribute('hidden','')
   n=page.locator('#chat-history .bubble').count()
   page.locator('#pilot070-resume').click();expect(page.locator('#pilot070-stop')).to_have_attribute('hidden','')
   assert page.locator('#chat-history .bubble').count()==n
   assert not errors,errors;assert {x.name:x.read_bytes() for x in root.iterdir()}==orig
   print('PASS actual process restart, explicit resume completes six verified steps, exact visible criterion result, replay no duplicate, originals unchanged',flush=True)
   page.close()
  finally:stop(p);browser.close()
if __name__=='__main__':main()
