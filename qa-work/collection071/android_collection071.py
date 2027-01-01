"""PROPOSED actual generated-app device gate; separately reviewed ephemeral emulator only."""
import os,sys,time,json,re,shlex,unicodedata,xml.etree.ElementTree as ET
from pathlib import Path
from android_controls import adb,capture,dump,wait_for,tap,OUT
from heldout071 import CASES
assert os.environ.get('BOB_DISPOSABLE_HISTORY')=='1' and adb('get-serialno').startswith(b'emulator-')
APK=Path(sys.argv[1]);DIR='/sdcard/Documents'
def ascii_value(x):return ''.join(c for c in unicodedata.normalize('NFKD',x.replace('ł','l').replace('Ł','L')) if not unicodedata.combining(c))
def bounds(n):return list(map(int,re.findall(r'\d+',n.get('bounds',''))))
def visible(n):
 b=bounds(n);return len(b)==4 and b[2]>b[0] and b[3]>b[1]
def at(pkg,label,kind=None,contains=False,scroll=True):
 def find(root):
  hits=[]
  for n in root.iter('node'):
   if n.get('package')!=pkg or not visible(n) or kind and n.get('class')!=kind:continue
   texts=[n.get('text',''),n.get('content-desc','')]
   if (any(label in t for t in texts) if contains else any(t==label or (n.get('class')=='android.widget.Button' and t.casefold()==label.casefold()) for t in texts)):hits.append(n)
  return hits[0] if len(hits)==1 else None
 r=ET.fromstring(dump());n=find(r)
 if n is not None:return n
 if scroll:
  for direction in (1,-1):
   for j in range(10):
    r=ET.fromstring(dump());box=next((x for x in r.iter('node') if x.get('package')==pkg and x.get('class')=='android.widget.ScrollView' and visible(x)),None)
    if box is None:break
    x,y,x2,y2=bounds(box);v=int(y+(y2-y)*.25);w=int(y+(y2-y)*.75)
    adb('shell','input','swipe',str((x+x2)//2),str(w if direction==1 else v),str((x+x2)//2),str(v if direction==1 else w),'300');time.sleep(.4)
    n=find(ET.fromstring(dump()))
    if n is not None:return n
 return wait_for(find,timeout=25)
def enter(pkg,label,value):
 tap(at(pkg,label,'android.widget.EditText'));adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67')
 for i in range(0,len(value),12):
  adb('shell','input','text',shlex.quote(value[i:i+12].replace(' ','%s')));time.sleep(.15)
 wait_for(lambda r:next((n for n in r.iter('node') if n.get('package')==pkg and n.get('content-desc')==label and n.get('text')==value),None),timeout=15)
 adb('shell','input','keyevent','4');time.sleep(.2)
def select_documents():
 def field(r):return next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('class')=='android.widget.EditText' and visible(n)),None)
 def folder(r):return next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('resource-id','').endswith('/header_title') and n.get('text')=='Files in Documents'),None)
 wait_for(field)
 if folder(ET.fromstring(dump())) is None:
  tap(wait_for(lambda r:next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('content-desc')=='Show roots'),None)))
  labels={'Internal storage','Internal shared storage',adb('shell','getprop','ro.product.model').decode().strip(),adb('shell','settings','get','global','device_name').decode().strip()}
  tap(wait_for(lambda r:next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('text') in labels),None)))
  tap(wait_for(lambda r:next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('text')=='Documents' and not n.get('resource-id','').endswith('/breadcrumb_text')),None)));wait_for(folder)
 return wait_for(field)
def export(pkg,result,fmt,name,expected):
 tap(at(pkg,'Zapisz '+result+' ('+fmt.upper()+')','android.widget.Button'))
 n=select_documents();tap(n);adb('shell','input','keycombination','113','29');adb('shell','input','keyevent','67');adb('shell','input','text',name)
 wait_for(lambda r:next((x for x in r.iter('node') if 'documentsui' in x.get('package','') and x.get('class')=='android.widget.EditText' and x.get('text')==name),None))
 tap(wait_for(lambda r:next((n for n in r.iter('node') if 'documentsui' in n.get('package','') and n.get('text','').upper() in ('SAVE','ZAPISZ') and visible(n)),None)))
 at(pkg,'Nowy lokalny plik zapisany i odczytany kontrolnie.',contains=True);actual=adb('exec-out','cat',DIR+'/'+name);assert actual==expected,(actual,expected)
# Explicit native-only ASCII fixture values and expected exact rows. Header labels retain Polish unicode.
EXPECTED=[
 (['Liczba pozycji: 3\nSprzęt | Kaucja\nWiertarka A | 10.20\nwiertarka B | 0.30\n=Wiertarka | 2.50','13'],['\ufeff"Sprzęt";"Kaucja"\r\n"Wiertarka A";"10.20"\r\n"wiertarka B";"0.30"\r\n"\'=Wiertarka";"2.50"\r\n','13']),
 (['0.3','2'],['0.3',None]),
 (['Liczba pozycji: 2\nUsterka | Data zgłoszenia\nZlacze | 2026-01-10\nUszczelka | 2026-01-11'],['\ufeff"Usterka";"Data zgłoszenia"\r\n"Zlacze";"2026-01-10"\r\n"Uszczelka";"2026-01-11"\r\n'])
]
for i,(_,spec,rows,params,*_) in enumerate(CASES,1):
 proof=json.loads((APK/f'case{i}.json').read_text());pkg=proof['package'];activity=pkg+'/pl.bob.collection.CollectionActivity'
 assert proof['permissions']==[] and proof['test_key_ephemeral'];adb('install',str(APK/f'case{i}.apk'),timeout=120);adb('shell','am','start','-W','-n',activity)
 at(pkg,'Liczba zapisanych wpisów: 0',contains=True)
 tap(at(pkg,'Dodaj wpis','android.widget.Button'));at(pkg,'Nie potwierdziłem operacji.',contains=True)
 adb('shell','am','force-stop',pkg);adb('shell','am','start','-W','-n',activity);at(pkg,'Liczba zapisanych wpisów: 0',contains=True)
 for j,row in enumerate(rows,1):
  for f,v in zip(spec['fields'],row):enter(pkg,'Wpis: '+f['label'],ascii_value(v))
  tap(at(pkg,'Dodaj wpis','android.widget.Button'));at(pkg,'Liczba zapisanych wpisów: '+str(j),contains=True)
 def query():
  for p in spec['parameters']:enter(pkg,'Filtr: '+p['label'],ascii_value(params[p['id']]))
  tap(at(pkg,'Oblicz widoki','android.widget.Button'));at(pkg,'Widoki obliczone z '+str(len(rows))+' zapisanych wpisów.',contains=True)
  for o,expected in zip(spec['outputs'],EXPECTED[i-1][0]):at(pkg,o['label']+':\n'+expected)
 query();capture('collection-'+str(i)+'-views')
 adb('shell','am','force-stop',pkg);adb('shell','am','start','-W','-n',activity);at(pkg,'Liczba zapisanych wpisów: '+str(len(rows)),contains=True);query()
 for j,(o,expected) in enumerate(zip(spec['outputs'],EXPECTED[i-1][1]),1):
  if expected is not None:export(pkg,o['label'],o['export'],f'Bob-QA071-collection-{i}-{j}.{o["export"]}',expected.encode())
  # Cancel the system picker without committing output; only Back while the
 # observed DocumentsUI root is foreground, stop as soon as app is visible.
 first=next(o for o in spec['outputs'] if o['export']!='none')
 tap(at(pkg,'Zapisz '+first['label']+' ('+first['export'].upper()+')','android.widget.Button'));select_documents()
 before=adb('shell','find',DIR,'-maxdepth','1','-type','f').splitlines()
 for k in range(4):
  r=ET.fromstring(dump());packages={n.get('package','') for n in r.iter('node') if visible(n)}
  if pkg in packages:break
  assert any('documentsui' in p for p in packages),packages
  adb('shell','input','keyevent','4');time.sleep(.6)
 else:raise AssertionError('cancel did not return to exact generated app')
 at(pkg,'Oblicz widoki','android.widget.Button');assert adb('shell','find',DIR,'-maxdepth','1','-type','f').splitlines()==before
 capture('collection-'+str(i)+'-restart-export')
 print('PASS native collection app',i,'actual records, filtered views, restart, exact SAF exports',flush=True)
