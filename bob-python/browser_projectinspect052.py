"""Actual Windows UI inspection of HTML, Python imports and PNG header."""
import os,sys,subprocess,tempfile,shutil,struct,zlib
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
ROOT=Path(__file__).parent.resolve()
def chunk(tag,data):
 return struct.pack('>I',len(data))+tag+data+struct.pack('>I',zlib.crc32(tag+data))
png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1024,512,8,6,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\x00\x00\x00\xff'*1024)*512))+chunk(b'IEND',b'')
html=b'<link rel="stylesheet" href="./style.css?v=2"><img src="missing.png"><script src="https://example.org/a.js"></script><img src="data:image/png;base64,abc"><img src="../token.txt"><a href="ignore.html">link</a><script>var x="<img src=ignore>";</script>'
source=b'import rootmod\nfrom .helper import f\nimport otherlib\n# import ignored\ndef f():\n    import nested\n'
bad=bytearray(png);bad[32]^=1
with tempfile.TemporaryDirectory() as td:
 d=Path(td);project=d/'project';project.mkdir();(project/'sub').mkdir()
 fixtures={'rootmod.py':b'raise RuntimeError("never import")','sub/helper.py':b'raise RuntimeError("never import")','sub/main.py':source,'sub/index.html':html,'sub/style.css':b'body{}','texture.png':png,'bad.png':bytes(bad)}
 for name,raw in fixtures.items():(project/name).write_bytes(raw)
 env={**os.environ,"HOME":td,"USERPROFILE":td}
 p=subprocess.Popen([sys.executable,'-c','import gui;gui.public_status=lambda:True;gui.main()','--project',str(project),'--port','18086','--memory',str(d/'memory.sqlite'),'--no-browser','--photo-only'],cwd=ROOT,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True,env=env)
 try:
  url=p.stdout.readline().strip().split("adres: ",1)[1]
  with sync_playwright() as pw:
   browser=pw.chromium.launch(executable_path=shutil.which("chromium") or shutil.which("google-chrome"),headless=True,args=["--no-sandbox"] if os.name!="nt" else [])
   page=browser.new_page(viewport={'width':480,'height':920});page.on("dialog",lambda x:x.accept());page.goto(url);expect.set_options(timeout=60000)
   def send(text,result,name,absent=()):
    page.locator('#chat-input').fill(text);page.locator('#chat-send').click();last=page.locator('#chat-history .bubble').last;expect(last).to_contain_text(result);expect(page.locator('#chat-send')).to_be_enabled()
    assert not any(s in last.inner_text() for s in absent)
    page.screenshot(path=str(ROOT/name));assert all((project/k).read_bytes()==v for k,v in fixtures.items())
   send("Sprawdź importy w pliku sub/main.py","Jawne importy Python: 3; lokalne kandydaty 2; niepotwierdzone 1","projectinspect052-imports.png",("import ignored","nested"))
   send("Sprawdź zasoby HTML w pliku sub/index.html","Zasoby HTML: 5; lokalne istniejące 1; brak 1; zewnętrzne 1; osadzone 1; niepotwierdzone 1","projectinspect052-html.png",("token.txt","example.org"))
   send("Sprawdź pamięć tekstury w pliku texture.png","2097152 B (2.00 MiB)","projectinspect052-png.png")
   send("Sprawdź wymiary PNG w pliku bad.png","Nie potwierdziłem nagłówka PNG","projectinspect052-held.png")
   page.locator("#tools-toggle").click();page.locator("#close").click();expect(page.locator("body")).to_contain_text("Agent zakończony");browser.close()
  p.communicate(timeout=20);assert p.returncode==0
  print("PASS Windows actual UI: imports, HTML local refs, PNG IHDR memory estimate and CRC guard; all source files unchanged, no code or network",flush=True)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=10)
