"""Actual browser UI, real blocking localhost child, no model weights."""
import os,sys,subprocess,tempfile,shutil,json,time,sqlite3
from contextlib import closing
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
TASK='Zmien plik example.py: funkcja label ma zwracac nazwe malymi literami. Zachowaj nazwe funkcji.'
SERVER=r'''
import os,sys,subprocess,json,time,hashlib
from pathlib import Path
from agent import Workspace,Memory,LocalModel
from managed_engine import ManagedEngine
from model_profiles import PROFILES,ModelProfile
import gui
root=Path(os.environ['BOB_QA_ROOT']);project=root/'project';project.mkdir()
file=project/'example.py';original='def label(name):\n    return name.upper()\n';file.write_text(original)
exe=root/'test-cpu';model=root/PROFILES['bielik15'].filename;light=root/PROFILES['3'].filename
exe.write_bytes(b'fixture');model.write_bytes(b'bielik');light.write_bytes(b'coder')
p=PROFILES['3'];PROFILES['3']=ModelProfile(p.label,p.filename,p.url,5,hashlib.sha256(b'coder').hexdigest())
processes=[]
def trace(event):
 with (root/'processes.jsonl').open('a',encoding='utf-8') as f:f.write(json.dumps(event)+'\n')
def spawn(cmd,**kwargs):
 assert all(p.poll() is not None for p in processes)
 p=subprocess.Popen([sys.executable,'qa_coder_inference_engine068.py',*cmd[1:]],**kwargs);processes.append(p);trace({'pid':p.pid,'role':Path(cmd[cmd.index('-m')+1]).name});return p
m=ManagedEngine(exe,model,ram=lambda:5*1024**3,spawn=spawn,client=LocalModel,logdir=root)
state=gui.State(Workspace(project),Memory(str(root/'memory.sqlite')),m)
# Create a genuine completed GoalFlow checkpoint using existing actual CSV readers.
(project/'Dane.csv').write_text('Nazwa,Cena\na,3\n');(project/'Drugi.csv').write_text('Nazwa,Cena\na,5\n')
prior=state.chat.send('Chcę sprawdzić strukturę obu plików Dane.csv i Drugi.csv.')
assert '2/2 ma odczyt' in prior['answer'],prior['answer']
verified=state.m.db.execute("SELECT value FROM chat_options WHERE name='local_goal_checkpoint068'").fetchone()[0]
assert json.loads(verified)['phase']=='done' and json.loads(verified)['next']==2
(root/'verified-before.json').write_text(verified,encoding='utf-8')
try:gui.serve(state,no_browser=True)
finally:
 m.stop();assert all(p.poll() is not None for p in processes)
 assert file.read_text()==original and m.preferred.samefile(model) and light.read_bytes()==b'coder'
 print('PROCESSES_STOPPED PROFILE_UNCHANGED SOURCE_UNCHANGED',flush=True)
'''
if __name__=='__main__':
 with tempfile.TemporaryDirectory() as td:
  d=Path(td);env={**os.environ,'HOME':td,'USERPROFILE':td,'BOB_QA_ROOT':td}
  p=subprocess.Popen([sys.executable,'-c',SERVER],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
  try:
   url=p.stdout.readline().strip().split('adres: ',1)[1]
   with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=shutil.which('chromium') or shutil.which('google-chrome'),headless=True,args=['--no-sandbox'] if os.name!='nt' else [])
    page=browser.new_page(viewport={'width':480,'height':920});page.goto(url);expect.set_options(timeout=60000)
    def send(q):page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    send(TASK);until=time.monotonic()+30
    while not (d/'blocked-coder').exists() and time.monotonic()<until:time.sleep(.03)
    assert (d/'blocked-coder').exists()
    expect(page.locator('#model-stop')).to_be_visible();page.screenshot(path=str(ROOT/'coderinf068-blocked.png'))
    start=time.monotonic();page.locator('#model-stop').click();expect(page.locator('#chat-history .bubble').last).to_contain_text('Zatrzymałem lokalny model programowania');expect(page.locator('#chat-send')).to_be_enabled();assert time.monotonic()-start<12
    assert (d/'project/example.py').read_text()=='def label(name):\n    return name.upper()\n'
    page.screenshot(path=str(ROOT/'coderinf068-stopped.png'))
    send('Napisz opis: Drugie pytanie testowe.');expect(page.locator('#chat-history .bubble').last).to_contain_text('QA gotowa odpowiedź');expect(page.locator('#chat-send')).to_be_enabled()
    (d/'allow-code').touch();send(TASK);expect(page.locator('#chat-history .bubble').last).to_contain_text('Przygotowałem poprawkę');expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/'coderinf068-recovered.png'))
    page.on('dialog',lambda dialog:dialog.accept());page.locator('#tools-toggle').click();page.locator('#close').click();expect(page.locator('body')).to_contain_text('Agent zakończony');browser.close()
   out,err=p.communicate(timeout=20);assert p.returncode==0 and 'PROCESSES_STOPPED' in out,(out,err)
   with closing(sqlite3.connect(d/'memory.sqlite')) as db:assert db.execute("SELECT value FROM chat_options WHERE name='local_goal_checkpoint068'").fetchone()[0]==(d/'verified-before.json').read_text(encoding='utf-8')
   rows=[json.loads(line) for line in (d/'processes.jsonl').read_text().splitlines()];assert [x['role'] for x in rows]==['qwen-coder-3b.gguf','bielik-15b-chat.gguf','qwen-coder-3b.gguf'],rows
   print('PASS actual Windows UI stopped in-flight temporary coding child, exact profile recovered; no source write or repeated failed request')
  finally:
   if p.poll() is None:p.terminate();p.communicate(timeout=10)
