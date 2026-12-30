"""Actual Windows UI named numerical repairs, no model or arbitrary project run."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
raw=b'{"max_fps":60, "x": "keep,}", "y": {"max_fps":99}}\r\n'
expected=b'{"max_fps":30, "x": "keep,}", "y": {"max_fps":99}}\r\n'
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
   send("Ustaw klucz max_fps w pliku bad.json na 30","Nie zmieniłem JSON","editcheck056-held.png")
   send("Ustaw klucz max_fps w pliku good.json na 30","Parametr ma już tę wartość","editcheck056-good.png")
   send("Ustaw klucz max_fps w pliku config.json na 30","Przygotowałem zmianę parametru max_fps","editcheck056-proposal.png")
   assert (project/'config.json').read_bytes()==raw
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   assert (project/'config.json').read_bytes()==expected
   assert (project/'decoy.json').read_bytes()==raw and (project/'bad.json').read_bytes()==bad and (project/'good.json').read_bytes()==good
   page.screenshot(path=str(ROOT/'editcheck056-saved.png'))
   send("Jak masz na imię?","Mam na imię","editcheck056-context.png")
   send("Czy ostatnia poprawka nadal jest w pliku?","nadal ma dokładnie zapisane bajty","editcheck056-current.png")
   (project/'config.json').write_bytes(b'{"max_fps":31}')
   send("Sprawdź zapis ostatniej poprawki","Nie potwierdziłem ostatniej zapisanej poprawki","editcheck056-stale.png")
   assert (project/'config.json').read_bytes()==b'{"max_fps":31}'

   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: last edit verified independently of prior chat, external modification detected without write",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
