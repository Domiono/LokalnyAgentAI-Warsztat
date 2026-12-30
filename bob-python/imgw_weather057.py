"""Public IMGW synoptic observations, fixed feed; the requested place is matched locally."""
import re,json,time,datetime,unicodedata
from decimal import Decimal
import public_web
HOST='danepubliczne.imgw.pl';URL='https://'+HOST+'/api/data/synop';CAP=128*1024;CACHE=None
ALIASES={'krakowie':'krakow','warszawie':'warszawa','poznaniu':'poznan','wroclawiu':'wroclaw','gdansku':'gdansk','lodz':'lodz','lodzi':'lodz','katowicach':'katowice','szczecinie':'szczecin','lublinie':'lublin'}
def request(text):
 m=re.fullmatch(r'(?iu)(?:pogoda(?:\s+w)?|jaka jest pogoda w|sprawdź pogodę w|sprawdz pogode w|jaka temperatura w)\s+([A-Za-ząćęłńóśźż .-]{2,50})[?!]?',text.strip())
 return m[1].strip() if m else None
def norm(s):
 s=s.lower().replace('ł','l');return re.sub(r'[^a-z0-9]','',unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode())
def parse(raw):
 if len(raw)>CAP:raise ValueError('limit')
 vals=json.loads(raw)
 if not isinstance(vals,list) or not 1<=len(vals)<=150:raise ValueError('format')
 rows=[]
 for r in vals:
  if not isinstance(r,dict):continue
  name=r.get('stacja');day=r.get('data_pomiaru');hour=r.get('godzina_pomiaru')
  if not isinstance(name,str) or not re.fullmatch(r'[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż .-]{2,60}',name) or not isinstance(day,str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}',day) or not isinstance(hour,str) or not re.fullmatch(r'\d{1,2}',hour):continue
  try:
   datetime.date.fromisoformat(day)
   if int(hour)>23:continue
   def number(field,lo,hi):
    v=r.get(field)
    if not isinstance(v,str) or not re.fullmatch(r'-?\d{1,4}(?:\.\d{1,3})?',v):return None
    return v if Decimal(lo)<=Decimal(v)<=Decimal(hi) else None
   temp=number('temperatura','-90','60')
   if temp is None:continue
   rows.append((name,day,int(hour),temp,number('wilgotnosc_wzgledna','0','100')))
  except (ValueError,ArithmeticError):continue
 if not rows:raise ValueError('no measured stations')
 return rows
def answer(rows,place,cached):
 key=norm(place);key=ALIASES.get(key,key)
 matches=[r for r in rows if norm(r[0])==key]
 if len(matches)!=1:return 'Nie potwierdziłem jednej stacji IMGW dla tej nazwy. Podaj dokładną nazwę stacji synoptycznej. Nie zgaduję pogody. Źródło: '+URL
 name,day,hour,temp,humidity=matches[0]
 out=f'IMGW-PIB — stacja {name}: temperatura {temp} °C, pomiar {day}, godzina raportowana {hour:02d}:00.'
 if humidity is not None:out+=f' Wilgotność względna {humidity}%.'
 if cached:out+='\nZapisany odczyt, bez ponownego łączenia.'
 return out+'\nTo ostatni dostępny pomiar stacji, nie prognoza ani pomiar pod Twoim adresem. Źródło: '+URL
def run(place):
 global CACHE
 if not isinstance(place,str) or not re.fullmatch(r'[A-Za-ząćęłńóśźż .-]{2,50}',place,re.I) or not norm(place):raise ValueError('place')
 if CACHE and time.monotonic()-CACHE[0]<120:return answer(CACHE[1],place,True),URL
 public_web.check_cooldown(HOST);conn=public_web.PinnedHTTPS(HOST,public_web.pinned_ip(HOST),18)
 try:
  conn.request('GET','/api/data/synop',headers={'Accept':'application/json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/0.57 public IMGW observations'})
  r=conn.getresponse()
  if r.status==429:public_web.record_rate_limit(HOST,r.getheader('Retry-After'))
  if r.status!=200 or not r.getheader('Content-Type','').lower().startswith('application/json') or r.getheader('Content-Encoding','identity').lower()!='identity':raise ValueError('response')
  rows=parse(r.read(CAP+1));CACHE=(time.monotonic(),rows);return answer(rows,place,False),URL
 finally:conn.close()
