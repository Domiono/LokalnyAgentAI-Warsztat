"""Actual Windows UI formatting/undo and structural JSON compare, no model."""
import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from json_format052 import format_json
ROOT=Path(__file__).parent.resolve()
a=b'{"removed":true,"nested":{"number":1.2300e+4,"a/b":"VALUE_ONE"},"arr":[1],"same":"VALUE_ONE"}'
b=b'{"added":null,"nested":{"number":"VALUE_TWO","a/b":{"x":2}},"arr":[{"new":2}],"same":"VALUE_TWO"}'
invalid=b'{"x":1,"\\u0078":2}'
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir()
 for name,raw in [('a.json',a),('b.json',b),('bad.json',invalid)]:(project/name).write_bytes(raw)
 env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18083','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
    assert "VALUE_ONE" not in last.inner_text() and "VALUE_TWO" not in last.inner_text()
    page.screenshot(path=str(ROOT/name))
    assert (project/'b.json').read_bytes()==b and (project/'bad.json').read_bytes()==invalid
   send("Porównaj strukturę plików a.json i b.json","usunięte ścieżki 1, nowe 2, zmienione typy 2","jsontools052-shape.png")
   send("Sformatuj plik bad.json","Nie przygotowałem formatowania","jsontools052-held.png")
   send("Sformatuj plik a.json","Potwierdziłem, że wszystkie znaki danych","jsontools052-proposal.png");assert (project/'a.json').read_bytes()==a
   page.get_by_role("button",name="Zapisz poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Ponownie odczytałem plik")
   expected=format_json(a.decode()).encode();assert (project/'a.json').read_bytes()==expected;page.screenshot(path=str(ROOT/'jsontools052-saved.png'))
   send("Cofnij ostatnią poprawkę","Przygotowałem cofnięcie","jsontools052-undo.png");assert (project/'a.json').read_bytes()==expected
   page.get_by_role("button",name="Cofnij poprawkę",exact=True).click();expect(page.locator('#chat-history .bubble').last).to_contain_text("Cofnięto poprawkę");assert (project/'a.json').read_bytes()==a
   page.screenshot(path=str(ROOT/'jsontools052-restored.png'))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: shape without values, duplicate held, exact approved format and undo, other files unchanged",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
