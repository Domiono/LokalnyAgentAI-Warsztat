import os,sys,subprocess,tempfile,shutil,json,sqlite3
from pathlib import Path
from contextlib import closing
from playwright.sync_api import sync_playwright,expect
from local_bundle_fixture069 import *
from pack_fixture057 import FILES as PBR_MAPS
from png_alpha056 import decode as decode_png
FILES={**FILES,**PBR_MAPS}
ROOT=Path(__file__).parent.resolve()
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/"project";project.mkdir()
 for n,b in FILES.items():p=project/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b)
 memory=d/"memory.sqlite"
 p=subprocess.Popen([sys.executable,'-c',"import gui;gui.public_status=lambda:True;gui.main()",'--project',str(project),'--port','18081','--memory',str(memory),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env={**os.environ,"HOME":td,"USERPROFILE":td})
 def anchor():
  with closing(sqlite3.connect(memory)) as db,closing(db.execute("SELECT detail FROM chat_anchors ORDER BY message_id DESC LIMIT 1")) as rows:return json.loads(rows.fetchone()[0])
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920},accept_downloads=True);page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(q,e):
    before=page.locator('#chat-history .bubble').count()
    page.locator('#chat-input').fill(q);page.locator('#chat-send').click()
    expect(page.locator('#chat-history .bubble')).to_have_count(before+2);last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(e);expect(page.locator('#chat-send')).to_be_enabled();return last
   def save(row,marker,paths,files,label):
    link=row.get_by_text("Zapisz lokalną kopię (ZIP)");expect(link).to_be_visible()
    with page.expect_download() as downloaded:link.click()
    target=ROOT/("localbundle069-"+label+".zip");downloaded.value.save_as(target);raw=target.read_bytes();check(raw,marker,paths,files);return raw
   send(PRE,"2/2 ma odczyt");held=send(MIXED,"Nie potwierdziłem dokładnego lokalnego zakresu");expect(held.get_by_text("Zapisz lokalną kopię (ZIP)")).to_have_count(0)
   (project/"Config.json").write_bytes(MUTATION);files={**FILES,"Config.json":MUTATION}
   first=send(PACK,"Przygotowałem lokalną kopię ZIP: 2 plików");a=anchor()
   page.goto("about:blank");page.goto(url);raw1=save(page.locator("#chat-history .bubble").last,a,["Dane.csv","Config.json"],files,"first")
   second=send(EXPLICIT,"Przygotowałem lokalną kopię ZIP: 2 plików");b=anchor();save(second,b,["Obraz.png","folder/Notatka ze spacja.txt"],files,"second")
   old=page.get_by_text("Zapisz lokalną kopię (ZIP)").first.locator("..");assert save(old,a,["Dane.csv","Config.json"],files,"historical")==raw1
   pbr="Spakuj mapy PBR AO ao.png roughness rough.png metallic metal.png"
   orm=send(pbr,"R = AO, G = roughness, B = metallic");assert anchor()["kind"]=="resized_png"
   with page.expect_download() as downloaded:orm.get_by_text("Zapisz kopię PNG").click()
   target=ROOT/"localbundle069-pbr.png";downloaded.value.save_as(target);rgb=decode_png(target.read_bytes())
   assert rgb[:3]==(8,8,3) and rgb[3]==bytes(c for y in range(8) for x in range(8) for c in (20+x,90+y,(x*17+y*3)%256))
   for tail in (" i wyślij"," i usuń ao.png"," do ZIP"):
    blocked=send(pbr+tail,"Nie potwierdziłem dokładnego lokalnego zakresu")
    expect(blocked.get_by_text("Zapisz lokalną kopię (ZIP)")).to_have_count(0);expect(blocked.get_by_text("Pokaż podgląd")).to_have_count(0)
   maps=send("Spakuj ao.png i rough.png i metal.png do ZIP","Przygotowałem lokalną kopię ZIP: 3 plików")
   save(maps,anchor(),["ao.png","rough.png","metal.png"],files,"pbr-maps")
   assert {f.relative_to(project).as_posix():f.read_bytes() for f in project.rglob("*") if f.is_file()}==files
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
print("PASS Windows actual local ZIP backups exact authorized source bytes, historical and mixed hold")
