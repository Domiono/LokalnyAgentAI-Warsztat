"""Actual Windows native DPAPI browser/State fixture; optional Linux-only synthetic QA protector.
No user DB/key, no private files. Windows path is default test.
"""
import os,sys,tempfile,subprocess,sqlite3,json,io,struct,wave,zlib
from pathlib import Path
from contextlib import closing
from fixtures070 import files
from test_gui_browser070 import api,stop
CHILD=r'''
import os,sys
from pathlib import Path
from fixtures070 import state
if os.getenv('BOB_METHOD_QA_LINUX')=='1':
 assert sys.platform!='win32'
 from cryptography.hazmat.primitives.ciphers.aead import AESGCM
 import private_experience070 as pe
 key=sys.stdin.buffer.read(32)
 class QA:
  def protect(self,raw):
   n=os.urandom(12);return n+AESGCM(key).encrypt(n,raw,b'synthetic-method-test')
  def unprotect(self,raw):
   try:return AESGCM(key).decrypt(raw[:12],raw[12:],b'synthetic-method-test')
   except Exception as e:raise ValueError('synthetic unavailable') from e
 pe.Dpapi=QA
 pe._private_root=lambda:Path(os.environ['LOCALAPPDATA'])/'LocalAgentAI'/'private-agent070'
else:assert sys.platform=='win32'
import gui
st,mem=state(Path(sys.argv[1]),Path(sys.argv[2]))
gui.serve(st,no_browser=True)
'''
def wav(rate,channels):
 b=io.BytesIO()
 with wave.open(b,'wb') as w:w.setparams((channels,2,rate,4,'NONE','not compressed'));w.writeframes(struct.pack('<'+'h'*(channels*4),*([0,1,-1,0]*channels)))
 return b.getvalue()
def png(w,h):
 def chunk(t,x):return struct.pack('>I',len(x))+t+x+struct.pack('>I',zlib.crc32(t+x)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\0'*(w*3))*h))+chunk(b'IEND',b'')
def seed(root):
 old=files();out={'Glos.wav':old['Mono.wav'],'Widok.png':old['Logo.png'],'Rejestr.csv':old['Tabela.csv'],'Echo.wav':wav(16000,2),'Kadr.png':png(600,450),'Wiersze.csv':b'Nazwa,Cena\nA,1\nB,2\nC,3\n'}
 for n,b in out.items():(root/n).write_bytes(b)
 return out
def server(root,db,app,key,qa):
 env={**os.environ,'LOCALAPPDATA':str(app.resolve(strict=True))}
 if qa:env['BOB_METHOD_QA_LINUX']='1'
 else:env.pop('BOB_METHOD_QA_LINUX',None)
 p=subprocess.Popen([sys.executable,'-u','-c',CHILD,str(root),str(db)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
 if qa:p.stdin.write(key);p.stdin.flush()
 p.stdin.close();url=p.stdout.readline().decode().strip().split()[-1];assert url.startswith('http://127.0.0.1:');return p,url
def open_page(browser,url):
 page=browser.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)));page.on('dialog',lambda d:d.accept());page.goto(url)
 page.locator('#pilot070-read summary').click();page.locator('#experience070-panel summary').click()
 return page,errors
def plan(page,names,expect,with_hint=False,run=True):
 a,b,c=names
 read=f'Podaj liczbę kanałów {a}, a w {b} rozdzielczość i liczbę kolumn {c}.'
 crit=f'Czy te wyniki spełniają warunki: {a} ma dokładnie 1 kanał i {b} ma dokładnie 400 x 220 i {c} ma dokładnie 2 kolumny?'
 page.locator('#pilot070-goal').fill(read);page.locator('#pilot070-rules').fill(crit);page.locator('#pilot070-prepare').click();page.locator('#pilot070-select').wait_for()
 assert ('Zapamiętana sprawdzona metoda.' in page.locator('#pilot070-preview').inner_text())==with_hint
 if run:
  page.locator('#pilot070-select').click()
  page.locator('#chat-history').get_by_text(expect,exact=False).last.wait_for(timeout=20000)
  from playwright.sync_api import expect as e
  e(page.locator('#pilot070-status')).to_contain_text('Wynik zapisany',timeout=20000)
def bankrow(db):
 with closing(sqlite3.connect(db)) as con:return con.execute("SELECT value FROM chat_options WHERE name='experience_bank070_HOLD'").fetchone()
def main():
 from playwright.sync_api import sync_playwright,expect
 qa=os.getenv('BOB_METHOD_QA_LINUX')=='1'
 assert (sys.platform=='win32' and not qa) or (sys.platform!='win32' and qa)
 with tempfile.TemporaryDirectory() as td,sync_playwright() as pw:
  work=Path(td).resolve(strict=True);root=work/'project';root.mkdir();app=work/'app';app.mkdir();orig=seed(root);db=work/'chat.sqlite';key=os.urandom(32)
  private=app/'LocalAgentAI'/'private-agent070';bdb=private/'experience.sqlite'
  opts={'headless':True}
  if os.getenv('BOB_PILOT070_CHROMIUM'):opts['executable_path']=os.environ['BOB_PILOT070_CHROMIUM']
  browser=pw.chromium.launch(**opts)
  one=('Glos.wav','Widok.png','Rejestr.csv');two=('Echo.wav','Kadr.png','Wiersze.csv')
  p,url=server(root,db,app,key,qa)
  try:
   assert api(url,'experience070_status',{},False)[0]==403
   assert api(url,'experience070_status',{})==(200,{'state':'disabled'});assert not bdb.exists()
   page,errors=open_page(browser,url)
   with page.expect_response(lambda x:x.url.endswith('/api/pilot070_read_enable')) as response:
    page.locator('#pilot070-enable').click()
   observed=response.value;body=observed.json()
   assert (observed.status,body)==(200,{'enabled':True}),('pilot opt-in HTTP',observed.status,body)
   page.locator('#pilot070-controls').wait_for()
   plan(page,one,'Warunki: 3 spełnionych, 0 niespełnionych.')
   page.locator('#experience070-enable').click();expect(page.locator('#experience070-status')).to_contain_text('Włączono pamięć metod')
   # Actual signed visible receipt source changed after result; teaching must refuse.
   (root/'Glos.wav').write_bytes(wav(22050,1))
   page.locator('#experience070-offer').click();expect(page.locator('#experience070-status')).to_contain_text('Nie zapamiętano')
   assert bankrow(bdb) is None
   (root/'Glos.wav').write_bytes(orig['Glos.wav'])
   page.locator('#experience070-offer').click();expect(page.locator('#experience070-status')).to_contain_text('Zapamiętano sprawdzoną metodę.')
   sealed=bankrow(bdb)[0];row=json.loads(sealed)['payload']['rows'][0];rid=row['id'];assert not row['revoked']
   for n in orig:assert n not in sealed
   assert '8000 Hz' not in sealed
   assert bankrow(db) is None
   page.locator('#experience070-list').click();expect(page.locator('#experience070-rows')).to_contain_text('Aktywna')
   assert rid[:12] in page.locator('#experience070-rows').inner_text()
   assert not errors,errors;page.close()
  finally:stop(p)
  p,url=server(root,db,app,key,qa)
  try:
   page,errors=open_page(browser,url);page.locator('#pilot070-controls').wait_for();page.locator('#experience070-list').click();expect(page.locator('#experience070-rows')).to_contain_text('Aktywna')
   assert rid[:12] in page.locator('#experience070-rows').inner_text()
   plan(page,two,'Warunki: 1 spełnionych, 2 niespełnionych.',with_hint=True,run=False)
   assert bankrow(bdb)[0]==sealed
   orig['Echo.wav']=wav(22050,2);(root/'Echo.wav').write_bytes(orig['Echo.wav'])
   page.locator('#pilot070-select').click();page.locator('#chat-history').get_by_text('22050 Hz',exact=False).last.wait_for(timeout=20000)
   expect(page.locator('#pilot070-status')).to_contain_text('Wynik zapisany')
   # Explicit second teach of an independently verified equivalent method.
   with page.expect_response(lambda x:x.url.endswith('/api/experience070_learn')) as response:page.locator('#experience070-offer').click()
   observed=response.value;assert observed.status==200 and observed.json()['receipt_id']
   newsealed=bankrow(bdb)[0];rrows=json.loads(newsealed)['payload']['rows'];assert len(rrows)==1 and not rrows[0]['revoked']
   newid=rrows[0]['id'];assert newid!=rid and len(newid)==64
   assert not errors,errors;page.close();stop(p)
   p,url=server(root,db,app,key,qa);page,errors=open_page(browser,url);page.locator('#pilot070-controls').wait_for()
   page.locator('#experience070-list').click();expect(page.locator('#experience070-rows')).to_contain_text('Aktywna');assert newid[:12] in page.locator('#experience070-rows').inner_text()
   plan(page,one,'',with_hint=True,run=False);assert bankrow(bdb)[0]==newsealed;page.locator('#pilot070-discard').click()
   print('PASS 071 repeated independently verified method coalesced, actual persisted advisory after restart',flush=True)
   page.locator('#experience070-list').click();page.locator('#experience070-rows').get_by_text('Wyłącz metodę',exact=True).click();expect(page.locator('#experience070-rows')).to_contain_text('Wyłączona')
   assert json.loads(bankrow(bdb)[0])['payload']['rows'][0]['revoked']
   plan(page,two,'',with_hint=False,run=False);page.locator('#pilot070-discard').click()
   plan(page,one,'Warunki: 3 spełnionych, 0 niespełnionych.');page.locator('#experience070-offer').click();expect(page.locator('#experience070-status')).to_contain_text('Nie zapamiętano')
   assert json.loads(bankrow(bdb)[0])['payload']['rows'][0]['revoked']
   print('PASS 071 actual revoked exact method not re-enabled by later verified explicit teach',flush=True)
   assert not errors,errors;page.close()
  finally:stop(p)
  # Real Windows current-user DPAPI ciphertext tamper only in disposable bank.
  with closing(sqlite3.connect(bdb)) as con:
   con.execute("UPDATE key_state SET envelope=? WHERE id=1",(b'bad synthetic ciphertext',));con.commit()
  p,url=server(root,db,app,key,qa)
  try:
   page,errors=open_page(browser,url);expect(page.locator('#experience070-status')).to_contain_text('Pamięć metod niedostępna')
   page.locator('#experience070-erase').click();expect(page.locator('#experience070-status')).to_contain_text('Usunięto pamięć metod urządzenia')
   assert bankrow(bdb) is None
   plan(page,one,'Warunki: 3 spełnionych, 0 niespełnionych.')
   assert {x.name:x.read_bytes() for x in root.iterdir()}==orig and bankrow(db) is None
   assert not errors,errors;page.close()
   print(('PASS Linux synthetic QA protector' if qa else 'PASS real Windows DPAPI')+' actual authenticated browser/State: private bank stale hold, consent, restart, advisory only/fresh second, revoke, corrupt key unavailable, erase and unaffected read pilot',flush=True)
  finally:stop(p);browser.close()
if __name__=='__main__':main()
