"""Actual Windows UI named numerical repairs, no model or arbitrary project run."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
raw=b'{"max_fps":60, "x":"keep,}", "max_fps":60, "y":{"max_fps":99}}\r\n'
expected=b'{ "x":"keep,}", "max_fps":60, "y":{"max_fps":99}}\r\n'
bad=b'{"max_fps":60,"max_fps":90}'
good=b'{"max_fps":30}'
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir()
 for name,content in [('config.json',raw),('bad.json',bad),('good.json',good),('decoy.json',raw)]:(project/name).write_bytes(content)
 env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18085','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled();page.screenshot(path=str(ROOT/name))
    assert (project/'decoy.json').read_bytes()==raw and (project/'bad.json').read_bytes()==bad and (project/'good.json').read_bytes()==good
   send("Usuń identyczne duplikaty kluczy w pliku bad.json","Nie przygotowałem zmiany","dedup056-held.png")
   send("Usuń identyczne duplikaty kluczy w pliku good.json","Nie ma identycznych duplikatów","dedup056-good.png")
   send("Usuń identyczne duplikaty kluczy w pliku config.json","Przygotowałem usunięcie 1 wcześniejszych identycznych wpisów","dedup056-proposal.png")
   assert (project/'config.json').read_bytes()==raw
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   assert (project/'config.json').read_bytes()==expected
   assert (project/'decoy.json').read_bytes()==raw and (project/'bad.json').read_bytes()==bad and (project/'good.json').read_bytes()==good
   page.screenshot(path=str(ROOT/'dedup056-saved.png'))
   send("Cofnij ostatnią poprawkę","Przygotowałem cofnięcie","dedup056-undo.png")
   page.get_by_role("button",name="Cofnij poprawkę",exact=True).click()
   expect(page.locator('#chat-history .bubble').last).to_contain_text("Cofnięto")
   assert (project/'config.json').read_bytes()==raw

   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: identical JSON duplicate removed only after approval, differing held, exact CRLF and nested preserved, undo byte-identical",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
