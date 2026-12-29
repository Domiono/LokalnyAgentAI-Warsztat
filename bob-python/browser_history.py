import os,sys,subprocess,tempfile,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).resolve().parent
script="""import gui,public_web
gui.public_status=lambda:True
data={'https://example.org/a':b'<title>Page A</title><main><p>Kaucja 180 zl.</p></main>','https://example.net/b':b'<title>Page B</title><main><p>Kaucja 250 zl.</p></main>'}
public_web.read_url=lambda u:public_web.extract(data[u],u)
gui.main()
"""
with tempfile.TemporaryDirectory() as d:
 p=subprocess.Popen([sys.executable,'-c',script,'--project',d,'--port','18080','--memory',str(Path(d)/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,'HOME':d})
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("google-chrome") or shutil.which("chromium"),headless=True,args=['--no-sandbox'])
   page=browser.new_page(viewport={'width':480,'height':920});page.goto(url)
   errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
   def send(t,expected):
    expect(page.locator('#chat-send')).to_be_enabled()
    page.locator('#chat-input').fill(t);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble').last).to_contain_text(expected)
    expect(page.locator('#chat-send')).to_be_enabled()
   send("Otwórz https://example.org/a","Odczytałem publiczną stronę")
   send("Otwórz https://example.net/b","Odczytałem publiczną stronę")
   send("Przeszukaj zapisane strony kaucja","Lokalne wyszukiwanie przeczytanych stron")
   bubble=page.locator('#chat-history .bubble').last
   expect(bubble).to_contain_text("180 zl");expect(bubble).to_contain_text("250 zl")
   expect(bubble.locator('button')).to_have_count(2)
   assert "https://example.org/a" not in bubble.inner_text()
   page.screenshot(path=str(ROOT/'local-history.png'))
   page.locator('#chat-input').fill("Mój niezapisany tekst")
   bubble.locator('button').first.click()
   expect(page.locator('#chat-history .bubble').last).to_contain_text("Odczytałem publiczną stronę: https://example.net/b")
   expect(page.locator('#chat-input')).to_have_value("Mój niezapisany tekst")
   assert not errors,errors
   browser.close()
  print("PASS Chromium: two-site history search, compact source buttons, explicit in-chat source read, draft preserved.")
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
