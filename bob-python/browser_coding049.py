"""Real Windows runner Chromium + real subprocess lifetime, mocked model responses only."""
import os,sys,subprocess,tempfile,shutil,json
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script=r'''
import os,sys,subprocess,tempfile
from pathlib import Path
import gui
from managed_engine import ManagedEngine
from agent import Workspace,Memory
from coding_case047 import SOURCE,DECOY
root=Path(os.environ["BOB_QA_ROOT"])
gui.public_status=lambda:True
for n in ("llama-server.exe","bielik-15b-chat.gguf","qwen3-4b-code.gguf"):(root/n).write_bytes(b"fixture")
(root/"vehicle_controller.gd").write_text(SOURCE)
(root/"speed_display.gd").write_text(DECOY)
trace=root/"trace.jsonl"
free=int(6.4*1024**3)
previous=[]
def spawn(cmd,**kwargs):
    if previous and previous[-1].poll() is None:raise RuntimeError("Two simultaneous engines")
    p=subprocess.Popen([sys.executable,str(Path.cwd()/"qa_fake_llama049.py"),*cmd[1:]],env={**os.environ,"BOB_QA_TRACE":str(trace)},**kwargs)
    previous.append(p)
    return p
m=ManagedEngine(root/"llama-server.exe",root/"bielik-15b-chat.gguf",ram=lambda:free,spawn=spawn,logdir=root)
# QA-only: replace large GGUF hash check with fixture. All actual Popen and stop/start logic is production.
m._verify_coder=lambda checkpoint=lambda:None:root/"qwen3-4b-code.gguf"
try:
    m.ensure()
    gui.serve(gui.State(Workspace(root),Memory(str(root/"memory.sqlite")),m),no_browser=True)
finally:
    m.stop()
    assert all(p.poll() is not None for p in previous)
    assert (root/"vehicle_controller.gd").read_text()==SOURCE
    assert (root/"speed_display.gd").read_text()==DECOY
    print("ALL_ENGINES_STOPPED; PROJECT_UNCHANGED",flush=True)
'''
with tempfile.TemporaryDirectory() as td:
 d=Path(td)
 env={**os.environ,"HOME":td,"USERPROFILE":td,"BOB_QA_ROOT":td}
 p=subprocess.Popen([sys.executable,'-c',script],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   page.goto(url);expect.set_options(timeout=60000)
   def send(q,i):
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(i*2)
    expect(page.locator('#chat-send')).to_be_enabled()
    return page.locator('#chat-history .bubble').last
   ans=send("Cześć, jak się masz?",1);expect(ans).to_contain_text("QA-ROZMOWA: Bielik dziala.")
   ans=send("Samochód nie hamuje. Znajdź w tej próbce przyczynę i pokaż poprawkę, nic jeszcze nie zapisuj.",2)
   expect(ans).to_contain_text("Brak hamowania po zwolnieniu gazu.")
   expect(ans).to_contain_text("speed = move_toward");page.screenshot(path=str(ROOT/"coding4-proposal.png"))
   ans=send("Co się zmieniło? Wyjaśnij krótko.",3);expect(ans).to_contain_text("Poprawka czeka pod rozmową na zapis");expect(ans).to_contain_text("speed = move_toward")
   page.screenshot(path=str(ROOT/"coding4-followup.png"))
   ans=send("Opowiedz mi krótką bajkę o sówce",4);expect(ans).to_contain_text("QA-ROZMOWA: Bielik dziala.")
   page.screenshot(path=str(ROOT/"coding4-restored.png"))
   assert not errors,errors
   # App's real local close button, including confirmation, not leaked tokens.
   page.on("dialog",lambda dialog:dialog.accept())
   page.locator("#tools-toggle").click()
   page.locator("#close").click()
   expect(page.locator("body")).to_contain_text("Agent zakończony")
   browser.close()
  stdout,stderr=p.communicate(timeout=20)
  assert p.returncode==0,(stdout,stderr)
  assert "ALL_ENGINES_STOPPED; PROJECT_UNCHANGED" in stdout,stdout
  trace=[json.loads(line) for line in (d/"trace.jsonl").read_text().splitlines()]
  starts=[e["model"] for e in trace if e["event"]=="start"]
  assert starts==["bielik-15b-chat.gguf","qwen3-4b-code.gguf","bielik-15b-chat.gguf"],trace
  Path(ROOT/"coding4-trace.json").write_text(json.dumps(trace,indent=2))
  print("PASS actual Chromium + real subprocess lifecycle, mocked inference. Three sequential engines (test 4B); original and decoy unchanged, both profiles restored.",flush=True)
 finally:
  if p.poll() is None:
   try:
    import urllib.request
    base,token=url.split("#")
    req=urllib.request.Request(base+"api/close",data=b"{}",headers={"X-Agent-Token":token,"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=3):pass
    p.wait(timeout=15)
   except (OSError,ValueError,NameError,subprocess.TimeoutExpired):
    if p.poll() is None:p.terminate();p.wait(timeout=10)
