"""Explicit persisted local task list; not an autonomous scheduler/runner."""
import re,json
from natural_chat import fold
from personal_memory import sensitive
CAP=30;MAX_TEXT=160
def request(text):
 if not isinstance(text,str) or len(text)>8000:return None
 raw=text.strip()
 m=re.fullmatch(r'(?ius)(?:dodaj|zapisz)\s+zadanie\s+do\s+listy\s*:\s*(.*)',raw)
 if m:return 'add',m[1].strip()
 t=fold(raw).rstrip(' .!?')
 if t in ('pokaz liste zadan','pokaz moje zadania','moja lista zadan'):return 'list',None
 m=re.fullmatch(r'(?:oznacz zadanie (\d{1,9}) jako wykonane|zakoncz zadanie z listy (\d{1,9}))',t)
 if m:return 'done',int(m[1] or m[2])
 m=re.fullmatch(r'(?:otworz ponownie|przywroc) zadanie z listy (\d{1,9})',t)
 if m:return 'reopen',int(m[1])
 m=re.fullmatch(r'usun zadanie z listy (\d{1,9})',t)
 if m:return 'remove',int(m[1])
 return None
def bad_title(s):
 return not isinstance(s,str) or not s.strip() or len(s)>MAX_TEXT or any(ord(c)<32 or ord(c)==127 for c in s) or sensitive(s) or bool(re.search(r'(?i)\b\d{11}\b|\b(?:ghp_|github_pat_|tvly-)[\w-]+',s))
def validate(raw):
 d=json.loads(raw)
 if not isinstance(d,dict) or type(d.get('next')) is not int or not 1<=d['next']<=999999999 or not isinstance(d.get('items'),list) or len(d['items'])>CAP:raise ValueError('state')
 seen=set()
 for r in d['items']:
  if not isinstance(r,dict) or type(r.get('id')) is not int or not 1<=r['id']<d['next'] or r['id'] in seen or type(r.get('done')) is not bool or bad_title(r.get('title')):raise ValueError('item')
  seen.add(r['id'])
 return d
def render(d):
 if not d['items']:return "Lokalna lista zadań jest pusta. Napisz „Dodaj zadanie do listy: …”."
 lines=["Lokalna lista zadań: "+str(sum(not r['done'] for r in d['items']))+" otwartych, "+str(sum(r['done'] for r in d['items']))+" wykonanych."]
 for r in d['items']:lines.append(f"{r['id']}. {'[wykonane]' if r['done'] else '[otwarte]'} {r['title']}")
 return "\n".join(lines)+"\nTo lista do ręcznego zarządzania, nie zadania wykonywane w tle."
def apply(raw,cmd):
 d=validate(raw);act,arg=cmd
 if act=='list':return raw,render(d),False
 if act=='add':
  if bad_title(arg):return raw,"Podaj zwykły opis zadania (maks. 160 znaków, bez danych dostępowych).",False
  duplicate=next((x for x in d['items'] if not x['done'] and fold(x['title'])==fold(arg)),None)
  if duplicate:return raw,f"Takie otwarte zadanie już jest na liście: {duplicate['id']}. Nie dodaję duplikatu.",False
  if len(d['items'])>=CAP:return raw,"Lista jest pełna. Usuń niepotrzebne zadanie z listy przed dodaniem następnego.",False
  if d['next']>=999999999:return raw,"Limit numerów zadań osiągnięty.",False
  i=d['next'];d['next']+=1;d['items'].append({'id':i,'title':arg,'done':False});answer=f"Dodałem do lokalnej listy zadanie {i}: {arg}. Nie uruchamiam go automatycznie."
 else:
  r=next((x for x in d['items'] if x['id']==arg),None)
  if r is None:return raw,f"Nie ma zadania {arg} na lokalnej liście.",False
  if act=='remove':d['items'].remove(r);answer=f"Usunąłem zadanie {arg} z lokalnej listy."
  elif act in ('done','reopen'):
   done=act=='done'
   if r['done']==done:return raw,f"Zadanie {arg} już jest {'wykonane' if done else 'otwarte'}.",False
   r['done']=done;answer=f"Oznaczyłem zadanie {arg} jako {'wykonane' if done else 'otwarte'}."
  else:raise ValueError('action')
 return json.dumps(d,ensure_ascii=False,separators=(',',':')),answer,True
