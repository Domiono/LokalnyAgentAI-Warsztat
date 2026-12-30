import os,subprocess,tempfile,sys
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from multifacet060_fixture import *
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/"result";OUT.mkdir(exist_ok=True)
SERVER=r"""
import gui,web_search,public_web
from multifacet060_fixture import *
calls=[]
def search(q):
 assert q.startswith("site:example.org "),q
 return {"links":[{"url":FAIL if "niedostepny" in q else URL,"label":"Wynik","snippet":OLD},{"url":"https://example.net/foreign","label":"Inna domena"}],"provider":"synthetic"}
def read(u):
 calls.append(u)
 if u==FAIL:raise OSError("synthetic outage")
 if u==COMPOST_URL:return public_web.extract(COMPOST_HTML.encode(),COMPOST_URL)
 assert u==URL,u
 return public_web.extract(HTML.encode(),FINAL)
gui.public_status=lambda:True
web_search.general_html=search
def general(q):
 assert "kompostowania" in q,q
 return {"links":[{"url":COMPOST_URL,"label":"Poradnik","snippet":"archived 99"}],"provider":"synthetic"}
web_search.search=general
public_web.read_url=read
gui.main()
assert calls==[URL,FAIL,COMPOST_URL],calls
"""
with tempfile.TemporaryDirectory() as td:
 env={**os.environ,"HOME":td,"USERPROFILE":td,"PYTHONPATH":str(ROOT/"qa-work"),"PYTHONUTF8":"1","LOCAL_AGENT_MODEL_MODE":"bielik_chat_preview"}
 p=subprocess.Popen([sys.executable,"-c",SERVER,"--project",td,"--port","18119","--memory",str(Path(td)/"test.sqlite"),"--no-browser","--photo-only"],cwd=ROOT/"bob-python",env=env,stdout=subprocess.PIPE,text=True,encoding="utf-8")
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(headless=True)
   page=browser.new_page(viewport={"width":480,"height":920});page.on("dialog",lambda d:d.accept());page.goto(url)
   expect.set_options(timeout=60000)
   def send(text,expected):
    page.locator("#chat-input").fill(text);page.locator("#chat-send").click()
    ans=page.locator("#chat-history .bubble").last
    expect(ans).to_contain_text(expected);expect(page.locator("#chat-send")).to_be_enabled()
    return ans
   a=send(REQUEST,ROWS[2])
   for x in ROWS[:3]:expect(a).to_contain_text(x)
   for x in (ROWS[3],OLD,"500 zł","40 zł"):expect(a).not_to_contain_text(x)
   expect(a.get_by_role("link",name="Zobacz stronę S1 (nowa karta)")).to_have_attribute("href",FINAL)
   expect(a.get_by_role("button",name="Otwórz źródło 1 · example.org")).to_have_attribute("title",FINAL)
   expect(a.locator("button")).to_have_count(1)
   page.locator("#work-preview summary").click()
   expect(page.locator("#work-preview-address")).to_have_text(FINAL)
   expect(page.locator("#work-preview-body")).to_contain_text(ROWS[0])
   page.screenshot(path=str(OUT/"desktop-multifacet060.png"))
   a=send("Sprawdz cytat S1: 50 zł za każde rozpoczęte 0,5 mm","Znalazłem ten cytat w zapisanym fragmencie")
   a=send(OFFLINE,"Nie potwierdzam odpowiedzi")
   expect(a).not_to_contain_text("500 zł");expect(a.locator("button")).to_have_count(0)
   page.screenshot(path=str(OUT/"desktop-offline060.png"))
   a=send("czy możesz przeszukiwać internet ?","Mogę odczytywać publiczne strony")
   expect(a).to_contain_text("Nie sprawdziłem teraz połączenia")
   a=send("możesz wygenerować model 3d samochodu?","dalszego dopracowania")
   a=send('co to znaczy "dalszego dopracowania" ?', "dodatkowego modelowania")
   expect(page.locator("#work-preview")).to_be_hidden()
   a=send("możesz wygenerować model 3d krzesła?", "Krzesło 3D z oparciem")
   expect(a.locator("img")).to_be_visible()
   page.screenshot(path=str(OUT/"desktop-chair060.png"))
   a=send(COMPOST_REQ,COMPOST_TEXT)
   expect(a.get_by_role("link",name="Zobacz stronę S1 (nowa karta)")).to_have_attribute("href",COMPOST_URL)
   expect(a).not_to_contain_text("archived 99")
   a=send("Przeszukaj internet o moim koncie","Podaj publiczny temat bez prywatnych danych")
   expect(a.locator("button")).to_have_count(0)
   page.screenshot(path=str(OUT/"desktop-explicit-research060.png"))
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.wait(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: three current source clauses, canonical preview, literal third quote, outage not asserted",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=20)
