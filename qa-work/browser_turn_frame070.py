"""Actual optional chat-frame browser UI fixture, requires pinned Playwright Chromium."""
import os,tempfile,pathlib,subprocess,sys,sqlite3
from contextlib import closing
from fixtures070 import setup,READ,CRIT
from test_gui_browser070 import server as synthetic_server,stop
from test_gui_http070 import stream
from playwright.sync_api import sync_playwright,expect
from test_gui_browser070 import api
NATIVE='--native-dpapi' in sys.argv
if NATIVE:assert sys.platform=='win32'
CHILD=r"""
import sys
from pathlib import Path
from agent import Workspace,Memory
from gui import State,PhotoOnlyModel,serve
s=State(Workspace(Path(sys.argv[1])),Memory(sys.argv[2]),PhotoOnlyModel(),network=False)
serve(s,no_browser=True)
"""
def server(root,db,key):
 if not NATIVE:return synthetic_server(root,db,key)
 # Dedicated temporary native app-private DPAPI directory; no key injection.
 env=dict(os.environ);private=db.parent.resolve(strict=True)/'private-localappdata';private.mkdir(exist_ok=True)
 env['LOCALAPPDATA']=str(private.resolve(strict=True))
 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(root),str(db)],stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 url=p.stdout.readline().decode().strip().split()[-1];assert url.startswith('http://127.0.0.1:')
 return p,url
def history(db):
 with closing(sqlite3.connect(db)) as c:return c.execute('SELECT id,role,content FROM chat_messages ORDER BY id').fetchall()
with tempfile.TemporaryDirectory() as d,sync_playwright() as pw:
 p=pathlib.Path(d);root=p/'project';root.mkdir();original=setup(root);db=p/'chat.sqlite';key=os.urandom(32)
 options={'headless':True}
 if os.getenv('BOB_PILOT070_CHROMIUM'):options['executable_path']=os.environ['BOB_PILOT070_CHROMIUM']
 browser=pw.chromium.launch(**options);proc,url=server(root,db,key)
 try:
  assert api(url,'turn070_status',{},False)[0]==403
  assert api(url,'turn070_status',{})[1]['enabled'] is False
  assert api(url,'pilot070_read_enable',{'confirmation':True})[0]==200
  code,preview=api(url,'pilot070_read_prepare',{'read_goal':READ,'criteria_goal':CRIT});assert code==200
  assert stream(url,{'op':'select','token':preview['token'],'confirmation':True})[-1]['result']['status']=='verified'
  page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url)
  expect(page.locator('#chat-history')).to_contain_text('Warunki: 2 spełnionych, 1 niespełnionych.')
  h=history(db)
  page.locator('#turn070-panel summary').click();page.locator('#turn070-enable').click();expect(page.locator('#turn070-disable')).to_be_visible()
  q='Co z tego wynika?';page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
  panel=page.locator('#turn070-choice');expect(panel).to_contain_text('Nowe zadanie czy poprzedni potwierdzony wynik?')
  expect(page.locator('#chat-input')).to_have_value(q)
  n=page.locator('#chat-history .bubble').count()
  panel.get_by_role('button',name='Pokaż poprzedni potwierdzony wynik').click()
  expect(panel).to_contain_text('nie sprawdzałem go ponownie');expect(panel).to_contain_text('2 spełnionych, 1 niespełnionych.')
  assert page.locator('#chat-history .bubble').count()==n and history(db)==h
  # Native DPAPI process restart: no historical replay or duplicate.
  assert not errors,errors;page.close();stop(proc);proc,url=server(root,db,key)
  assert history(db)==h
  page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url)
  expect(page.locator('#chat-history')).to_contain_text('Warunki: 2 spełnionych, 1 niespełnionych.')
  assert api(url,'turn070_status',{})[1]['enabled'] is True
  panel=page.locator('#turn070-choice')
  # Same-history actual newer public preview leaves old button inert; no network.
  assert api(url,'pilot070_public_enable',{'confirmation':True})[0]==200
  page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
  expect(panel.get_by_role('button',name='Anuluj')).to_be_visible()
  data={'url_a':'https://a.example.org/doc','url_b':'https://b.example.org/doc','topic':'masy Lira','phrase':'Masa Lira','measure_before':'','measure_unit':'','measure_after':''}
  code,newer=api(url,'pilot070_public_prepare',data);assert code==200 and newer['network_started'] is False
  with page.expect_response(lambda r:r.request.method=='POST' and r.url.endswith('/api/turn070_choose')) as stale:
   panel.get_by_role('button',name='Anuluj').click()
  assert stale.value.status==400 and history(db)==h
  expect(page.locator('#chat-progress')).to_contain_text('Zakres rozmowy się zmienił.')
  # Newer peer remains its own exact owner, confirmed via valid token discard.
  assert api(url,'pilot070_public_discard',{'confirmation':True,'token':newer['token']})[0]==200
  # The exact prior receipt remains until explicit new/cancel.
  old_button=panel.get_by_role('button',name='Nowe zadanie').element_handle()
  page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
  # The old panel can still be visible while the browser waits for the chat
  # lock. Assert actual removal and replacement before selecting a new token.
  page.wait_for_function('(old) => !old.isConnected',arg=old_button)
  expect(panel).to_contain_text('Nowe zadanie czy poprzedni potwierdzony wynik?')
  expect(page.locator('#chat-send')).to_be_enabled()
  panel.get_by_role('button',name='Nowe zadanie').click()
  expect(page.locator('#chat-input')).to_have_value(q);assert page.locator('#chat-history .bubble').count()==n
  expect(panel).to_be_empty()
  page.locator('#chat-input').fill('Sprawdź strukturę CSV w pliku Tabela.csv');page.locator('#chat-send').click()
  expect(page.locator('#chat-history .bubble')).to_have_count(n+2)
  expect(page.locator('#chat-history .bubble').last).to_contain_text('rekordy danych 2')
  expect(page.locator('#chat-history .bubble').nth(n)).to_contain_text('Sprawdź strukturę CSV w pliku Tabela.csv')
  assert not errors,errors;assert {x.name:x.read_bytes() for x in root.iterdir()}==original
  print('PASS FRAME070 WINDOWS_DPAPI_UI' if NATIVE else 'PASS FRAME070 SYNTHETIC_BROWSER_UI',flush=True)
 finally:stop(proc);browser.close()
