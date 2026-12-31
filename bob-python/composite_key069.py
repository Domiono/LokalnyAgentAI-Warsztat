"""User-owned composite CSV uniqueness requirement. No key values are persisted."""
import json,re,sqlite3
from natural_chat import fold
from agent import digest
from json_requirements069 import field_ok
from program_adapters import clean_part,safe_path as resolve_path
from personal_memory import sensitive
from project_read import scrub
from csv_check053 import parse
KEY='composite_key069'
PATH=r'[A-Za-z0-9_./-]{1,155}\.csv'
COL=r'[A-Za-z][A-Za-z0-9_-]{0,39}'
BAD='Nie potwierdziłem składni wymagania lub poprawnego CSV. Nie zmieniam pamięci ani pliku.'
MISSING='Nie mam zapamiętanego klucza złożonego dla tego pliku i projektu.'
STALE='Plik, projekt lub pamięć zmieniły się podczas kontroli. Niczego nie zapisałem.'
def safe_path(p):
 return isinstance(p,str) and bool(re.fullmatch(PATH,p,re.I)) and len(p.split("/"))<=8 and all(clean_part(x) for x in p.split("/")) and not sensitive(p) and scrub(p)==p
def request(text):
 if not isinstance(text,str) or len(text)>400:return None
 t=text.strip().rstrip('.!?')
 m=re.fullmatch(r'(?iu)zapami[ęe]taj, [żz]e w ('+PATH+r') para ('+COL+r') i ('+COL+r') musi by[ćc] unikalna',t)
 if m:return 'save',m[1],m[2],m[3]
 m=re.fullmatch(r'(?iu)(zapami[ęe]taj|zmie[ńn]) klucz z[łl]o[żz]ony w ('+PATH+r'):\s*('+COL+r') i ('+COL+r')',t)
 if m:return ('save' if fold(m[1])=='zapamietaj' else 'replace',m[2],m[3],m[4])
 m=re.fullmatch(r'(?iu)(usu[ńn]|sprawd[źz]) zapami[ęe]tany klucz z[łl]o[żz]ony w ('+PATH+r')',t)
 if m:return ('drop' if fold(m[1])=='usun' else 'check',m[2],None,None)
 m=re.fullmatch(r'(?iu)sprawd[źz] klucz z[łl]o[żz]ony w ('+PATH+r') wed[łl]ug wymagania z ('+PATH+r')',t)
 if m:return ('compare',m[2],m[1],None)
 if re.match(r'^(?:zapamietaj|zmien|sprawdz|usun) (?:zapamietany )?klucz zlozony\b',fold(t)):return ('bad',None,None,None)
 return None
def load(raw):
 def unique(xs):
  d=dict(xs)
  if len(d)!=len(xs):raise ValueError(BAD)
  return d
 if not isinstance(raw,str) or len(raw)>60000:raise ValueError(BAD)
 data=json.loads(raw,object_pairs_hook=unique)
 if not isinstance(data,dict) or len(data)>24:raise ValueError(BAD)
 for k,cols in data.items():
  if not re.fullmatch('[a-f0-9]{64}',k) or not isinstance(cols,list) or len(cols)!=2 or not all(field_ok(c) for c in cols) or cols!=sorted(set(cols)):raise ValueError(BAD)
 return data
def report(source,cols):
 if not isinstance(source,str) or len(source.encode('utf-8'))>80000 or scrub(source)!=source:raise ValueError(BAD)
 options=[]
 for sep in (',',';','\t'):
  try:rows=parse(source,sep)
  except ValueError:continue
  if rows and len(rows[0])>1:options.append(rows)
 if len(options)!=1:raise ValueError(BAD)
 rows=options[0];header=rows[0]
 if len(set(header))!=len(header) or any(c not in header for c in cols) or any(not c.strip() for c in header):raise ValueError(BAD)
 ix=[header.index(c) for c in cols];groups={};empty=shape=0
 for n,row in enumerate(rows[1:],2):
  if len(row)!=len(header):shape+=1;continue
  pair=tuple(row[i] for i in ix)
  if any(not c.strip(' \t\r\n\v\f') for c in pair):empty+=1;continue
  groups.setdefault(pair,[]).append(n)
 repeats=[v for v in groups.values() if len(v)>1]
 verdict='NIEZGODNE' if repeats or empty or shape else ('ZGODNE' if len(rows)>1 else 'NIEPOTWIERDZONE')
 return (f'Klucz złożony ({cols[0]} + {cols[1]}): {verdict}. Rekordy {len(rows)-1}; grupy powtórzonych par {len(repeats)}; puste składniki {empty}; zły układ {shape}.'
  + ''.join('\n• Numery rekordów: '+', '.join(map(str,v[:10])) for v in repeats[:8])
  +'\nPorównuję dokładne pary pól, nie pojedyncze kolumny. Nie pokazuję ani nie zapamiętuję wartości pól i nie zmieniam CSV.')
def apply(raw,project,cmd,source=None):
 mode,path,a,b=cmd
 if not safe_path(path) or not re.fullmatch('[a-f0-9]{64}',project):raise ValueError(BAD)
 key=digest(project+'\n'+path);data=load(raw);cols=data.get(key)
 if mode=='drop':
  if cols is None:return MISSING,None
  del data[key];return 'Usunąłem wymaganie klucza złożonego. CSV bez zmian.',json.dumps(data,separators=(',',':'))
 if mode in ('check','compare'):
  if cols is None:return MISSING,None
  return report(source,cols)+ ('\nNie zapisałem wymagania dla drugiego pliku.' if mode=='compare' else ''),None
 if mode not in ('save','replace') or not field_ok(a) or not field_ok(b) or a==b:raise ValueError(BAD)
 pair=sorted([a,b])
 if cols and cols!=pair and mode=='save':return 'Jest już inny zapamiętany klucz. Napisz „Zmień klucz złożony”, aby go zastąpić.',None
 if mode=='replace' and not cols:return MISSING,None
 if not cols and len(data)>=24:raise ValueError(BAD)
 ans=report(source,pair);data[key]=pair
 return 'Zapamiętałem Twoje wymaganie unikalności par. '+ans,json.dumps(data,separators=(',',':'))
def stored(chat):
 row=chat.db.execute('SELECT value FROM chat_options WHERE name=?',(KEY,)).fetchone()
 return row[0] if row else '{}'
def read_bytes(w,path):
 with resolve_path(w.root,path,{".csv"}).open("rb") as f:raw=f.read(80001)
 if len(raw)>80000:raise ValueError(BAD)
 return raw
def handle(chat,cmd):
 mode,path,a,b=cmd;w=chat.s.w
 try:
  target=a if mode=='compare' else path
  if not safe_path(path) or not safe_path(target) or mode=='compare' and a==path:return BAD
  project=chat.project_key();raw=stored(chat)
  source=None if mode=='drop' else read_bytes(w,target).decode('utf-8')
  answer,updated=apply(raw,project,cmd,source)
  if project!=chat.project_key() or raw!=stored(chat) or source is not None and source!=read_bytes(w,target).decode('utf-8'):return STALE
  if updated is not None:
   load(updated)
   with chat.db:
    chat.db.execute("INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)",(KEY,'{}'))
    if chat.db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=?',(updated,KEY,raw)).rowcount!=1:return STALE
  return answer
 except (ValueError,OSError,TypeError,KeyError,UnicodeError,sqlite3.Error,RecursionError):return BAD
