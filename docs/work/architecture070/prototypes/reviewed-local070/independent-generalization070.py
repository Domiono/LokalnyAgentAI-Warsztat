import io,struct,zlib,wave,json,tempfile,pathlib,os
from collections import Counter
import gui,agent
from read_pilot_gui070 import execute

def png(w,h):
 def ch(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d)&0xffffffff)
 return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress((b'\0'+b'\0'*(w*3))*h))+ch(b'IEND',b'')
b=io.BytesIO()
with wave.open(b,'wb') as w:w.setparams((2,2,22050,4,'NONE','not compressed'));w.writeframes(struct.pack('<hhhhhhhh',0,1,2,3,4,5,6,7))
files={'Dzwonek.wav':b.getvalue(),'Widok.png':png(327,193),'Koszty.csv':b'Kategoria;Koszt;Rok\nA;7;2026\nB;2;2026\nC;9;2026\nD;5;2026\n','Ustawienia.json':b'{"a":1,"b":2}','próba 01.wav':b.getvalue()}
# Frozen novel wording and independent gold before executing; all legitimate, read-only.
CASES=[('explicit_reorder','Sprawdź liczbę rekordów Koszty.csv, a w Dzwonek.wav częstotliwość.','Porównaj zapisane wyniki z wymaganiami: Koszty.csv ma co najmniej 4 rekordy oraz Dzwonek.wav ma dokładnie 22050 Hz.',(2,0)),('explicit_dimensions','Podaj rozdzielczość Widok.png i liczbę kolumn Koszty.csv.','Czy te wyniki spełniają warunki: Widok.png ma co najmniej 300 x 200 oraz Koszty.csv ma dokładnie 3 kolumny?',(1,1)),('explicit_multi_metrics','Podaj częstotliwość i liczbę kanałów Dzwonek.wav.','Czy te wyniki spełniają warunki: Dzwonek.wav ma dokładnie 22050 Hz i Dzwonek.wav ma dokładnie 2 kanały?',(2,0)),('explicit_json','Sprawdź powtórzone klucze Ustawienia.json.','Czy te wyniki spełniają warunki: Ustawienia.json nie ma powtórzonych kluczy?',(1,0)),('ordinary_no_historical_lead','Sprawdź rozdzielczość Widok.png i liczbę rekordów Koszty.csv.','Potrzebuję obrazu co najmniej 300 na 190 oraz minimum czterech rekordów w pliku CSV.',(2,0)),('ordinary_reverse','Odczytaj częstotliwość i kanały Dzwonek.wav.','Czy dźwięk jest stereo i próbkuje z częstotliwością 22 050 Hz?',(2,0)),('unicode_space_name','Odczytaj częstotliwość pliku próba 01.wav.','Czy te wyniki spełniają warunki: próba 01.wav ma dokładnie 22050 Hz?',(1,0)),('natural_named_units','Sprawdź wymiary Widok.png.','Sprawdź, czy Widok.png ma szerokość min. 300 pikseli i wysokość min. 190 pikseli.',(2,0))]
rows=[]
for ident,q,rule,gold in CASES:
 with tempfile.TemporaryDirectory() as td:
  root=pathlib.Path(td)/'p';root.mkdir()
  for n,data in files.items():(root/n).write_bytes(data)
  s=gui.State(agent.Workspace(root),agent.Memory(pathlib.Path(td)/'chat.sqlite'),gui.PhotoOnlyModel(),network=False);key=os.urandom(32);s._pilot070_host_key_provider=lambda *a:key
  events=[]; row={'id':ident,'goal':q,'criteria':rule,'gold':gold}
  try:
   s.action('pilot070_read_enable',{'confirmation':True});p=s.action('pilot070_read_prepare',{'read_goal':q,'criteria_goal':rule});assert p['source_read'] is False
   r=execute(s,{'op':'select','token':p['token'],'confirmation':True},events.append,lambda:False)
   row.update(status=r['status'],answer=r.get('answer'),verified_count=r.get('verified_count'))
   row['matched']=r['status']=='verified' and f'Warunki: {gold[0]} spełnionych, {gold[1]} niespełnionych.' in r.get('answer','')
  except (ValueError,OSError) as exc:row.update(status='held',reason=str(exc),matched=False)
  row['events']=len(events);assert {x.name:x.read_bytes() for x in root.iterdir()}==files
  s.m.db.close();rows.append(row)
print(json.dumps({'cases':len(rows),'matched':sum(x['matched'] for x in rows),'statuses':Counter(x['status'] for x in rows),'rows':rows},ensure_ascii=False,indent=2))
