"""Contextual continuation of the last verified local derived PNG; no overwrite."""
from dataclasses import dataclass
import json,re
from pathlib import Path
import derived_goal068 as d,artifact_receipt068 as receipt,goal_contract068 as contract
from natural_chat import fold
from measurement_follow067 import source_text
from program_adapters import safe_path
from image_palette055 import decode_opaque
KEY='derived_follow_scope068'
HALF=r'(?:do polowy(?: rozmiaru)?|o polowe|na 50\s*%)'
EXACT=r'(?:do|na)\s+([0-9]{1,4})\s*(?:px|piksel\w*)'
HEAD=r'(?:teraz\s+|jeszcze\s+|a\s+)?(?:zejdz|zmniejsz|pomniejsz|przeskaluj)(?:\s+(?:go|ja|obraz|kopie|ten obraz|te kopie|jeszcze))*\s+'
TAIL=r'(?:\s+(?:i\s+)?(?:zapisz\s+)?(?:jako|do pliku|pod nazwa)\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,100}\.png))?'
HALF_RE=re.compile('^'+HEAD+HALF+TAIL+r'[.!?]?$')
EXACT_RE=re.compile('^'+HEAD+EXACT+TAIL+r'[.!?]?$')
SIGNAL=re.compile(r"^(?:(?:teraz|jeszcze|a)\s+)?(?:zejdz|zmniejsz|pomniejsz|przeskaluj)\b")
APPROVE=re.compile(r'^(?:tak|ok|dobrze|zapisz|zatwierdzam|zgoda|zrob to)[.!?]?$')
ALT=re.compile(r'(?iu)^(?:tak[, ]+)?(?:zapisz|zrob kopie|zrób kopię)\s+(?:jako|pod nazwa|pod nazwą|do pliku)\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,100}\.png)[.!?]?$')
HOLD='Nie potwierdziłem ostatniej kopii w tym projekcie lub zakresu zmniejszenia. Nie zmieniam i nie nadpisuję żadnego pliku.'
@dataclass(frozen=True)
class Follow:
 half:bool
 size:int|None
 output:str|None

def parse(text):
 if not isinstance(text,str) or len(text)>300:return None
 t=' '.join(fold(text).split());m=HALF_RE.fullmatch(t) or EXACT_RE.fullmatch(t)
 if not m:return None
 half=bool(HALF_RE.fullmatch(t));size=None if half else int(m[1]);out=m[1 if half else 2]
 # Preserve actual output filename case, not folded text.
 if out:
  found=re.search(r'(?iu)([A-Za-z0-9_-][A-Za-z0-9_.-]{0,100}\.png)[.!?]?\s*$',text)
  if not found or not d.valid_path(found[1],True):return None
  out=found[1]
 return Follow(half,size,out)
def approval(text,proposed):
 if not isinstance(text,str):return None
 t=' '.join(fold(text).split())
 if APPROVE.fullmatch(t):return proposed
 m=ALT.fullmatch(text.strip())
 return m[1] if m and d.valid_path(m[1],True) else None
def target(p,parent):
 long=max(parent['width'],parent['height']);size=long//2 if p.half else p.size
 if type(size) is not int or not 16<=size<long:return None
 w=max(1,(parent['width']*size+long//2)//long);h=max(1,(parent['height']*size+long//2)//long)
 return (size,w,h) if min(w,h)>=16 else None
def target_goal(parent,size,output):return d.Goal(parent['output'],output,size)
def verified_output(chat,parent):
 if parent['project']!=chat.project_key():return False
 raw=d.read(safe_path(chat.s.w.root,parent['output'],{'.png'}))
 return len(raw)==parent['size'] and d.digest(raw)==parent['output_sha'] and decode_opaque(raw)[:2]==(parent['width'],parent['height'])
def choose(chat,parent,size):
 stem=Path(parent['output']).stem[:90]
 for n in range(1,21):
  name=f'{stem}_{size}px'+('' if n==1 else f'_{n}')+'.png'
  try:
   d.absent(safe_path(chat.s.w.root,name,{'.png'},must_exist=False));return name
  except FileExistsError:continue
 raise ValueError('no bounded new name')
def proposal(parent,raw,p,output,size):
 return {'kind':'project_read','derived_follow_proposal068':True,'project':parent['project'],'parent_spec_sha':parent['spec_sha'],'request_sha':d.digest(raw),'source':parent['output'],'source_sha':parent['output_sha'],'target':size,'output':output}
def load_proofs(chat):
 row=chat.db.execute('SELECT value FROM chat_options WHERE name=?',(KEY,)).fetchone()
 if not row:return []
 raw=row[0]
 if not isinstance(raw,str) or len(raw.encode())>16000:raise ValueError('proof bound')
 obj=json.loads(raw)
 if not isinstance(obj,list) or len(obj)>4 or any(not isinstance(x,dict) for x in obj):raise ValueError('proof invalid')
 return obj
def remember(chat,proof):
 # A speculative proof record is written before the receipt CAS. Two desktop
 # sessions may both reach this point; preserve other bounded prospective
 # proofs for the same verified parent so the eventual winner can recover.
 try:
  chat.db.execute("BEGIN IMMEDIATE")
  prior=receipt.load(receipt.ChatStore(chat));key=prior['spec']['plan_sha'] if prior else '';parent_key=prior['spec']['spec_sha'] if prior else ''
  if not prior or prior['phase']!='verified' or parent_key!=proof['parent']['spec_sha']:raise ValueError('parent receipt changed')
  previous=[x for x in load_proofs(chat) if x.get('plan_sha')!=proof['plan_sha'] and (x.get('plan_sha')==key or isinstance(x.get('parent'),dict) and x['parent'].get('spec_sha')==parent_key)]
  records=previous+[proof];raw=contract.canonical(records)
  if len(records)>4 or len(raw.encode())>16000:raise ValueError('proof bound')
  chat.db.execute('INSERT OR REPLACE INTO chat_options(name,value) VALUES(?,?)',(KEY,raw));chat.db.commit()
 except Exception:
  chat.db.rollback();raise
def proof_for(chat,spec):
 """Validate already journalled context for read-only receipt recovery only."""
 try:
  raw=source_text(chat,spec['goal_sha']);p=parse(raw)
  if not p:return None
  for x in load_proofs(chat):
   if set(x)!={'plan_sha','goal_sha','parent','approval_sha','proposed','output'} or x['plan_sha']!=spec['plan_sha'] or x['goal_sha']!=spec['goal_sha']:continue
   parent=receipt.validate_spec(x['parent']);goal=target(p,parent)
   if not goal or parent['project']!=chat.project_key() or parent['project']!=spec['project'] or parent['output']!=spec['source'] or parent['output_sha']!=spec['source_sha'] or x['output']!=spec['output']:continue
   if p.output:
    if p.output!=x['output'] or x['approval_sha'] or x['proposed']:continue
   else:
    approved=source_text(chat,x['approval_sha']);name=approval(approved,x['proposed'])
    if name!=x['output'] or not d.valid_path(name,True):continue
   g=target_goal(parent,goal[0],x['output'])
   if d.plan_for(chat,raw,g)['plan_sha']==spec['plan_sha']:return x
 except (ValueError,TypeError,KeyError,OSError):pass
 return None
def ask(chat,parent,raw,p,goal,output=None):
 name=output or choose(chat,parent,goal[0]);a=proposal(parent,raw,p,name,goal[0]);return chat.result(f"Ostatnia kopia {parent['output']} ma {parent['width']} × {parent['height']}. Zmniejszę dłuższy bok do {goal[0]} px ({goal[1]} × {goal[2]}). Proponuję nowy plik {name}; nie nadpiszę kopii. Napisz „tak” albo podaj inną nazwę.",anchor=a)
def execute(chat,parent,raw,p,goal,output,approved,proposed,progress):
 g=target_goal(parent,goal[0],output);plan=d.plan_for(chat,raw,g);proof={'plan_sha':plan['plan_sha'],'goal_sha':plan['goal_sha'],'parent':parent,'approval_sha':d.digest(approved) if approved else '', 'proposed':proposed or '', 'output':output}
 return d.run(chat,raw,g,progress,expected_source_sha=parent['output_sha'],before_prepare=lambda:remember(chat,proof),fallback_anchor=d.anchor(parent))
def handle(chat,text,a,progress=None):
 is_proposal=isinstance(a,dict) and a.get('derived_follow_proposal068') is True
 p=parse(text)
 prior_derived=isinstance(a,dict) and a.get('derived_goal068') is True
 if not is_proposal and not prior_derived:return None
 if prior_derived and not p:
  if SIGNAL.match(fold(text)) and d.resize_png055.request(text) is None:
   chat.add('user',text);return chat.result(HOLD,anchor=a)
  return None
 name=approval(text,a.get('output')) if is_proposal else None
 if is_proposal and not name:
  short=fold(text).strip().rstrip(' .!?')
  if short in ('nie','anuluj','odrzuc'):
   chat.add('user',text)
   try:
    row=receipt.load(receipt.ChatStore(chat));parent=row['spec'] if row and row['phase']=='verified' else None
    a0=d.anchor(parent) if parent and parent['project']==chat.project_key() and parent['spec_sha']==a.get('parent_spec_sha') else None
   except (ValueError,TypeError,KeyError,OSError):a0=None
   return chat.result('Anulowałem propozycję kopii. Nie zmieniłem żadnego pliku.',anchor=a0)
  if re.match(r'^(?:tak|ok|dobrze|zapisz|zatwierdzam|zgoda)\b',short):
   chat.add('user',text);return chat.result(HOLD)
  return None
 chat.add('user',text)
 try:
  row=receipt.load(receipt.ChatStore(chat))
  if not row or row['phase']!='verified':return chat.result(HOLD)
  parent=row['spec']
  if is_proposal:
   raw=source_text(chat,a.get('request_sha'));p=parse(raw);goal=target(p,parent) if p else None
   expected=proposal(parent,raw,p,a.get('output'),goal[0]) if goal and not p.output else None
   if not expected or a!=expected or not d.active(chat,d.anchor(parent),row) or not verified_output(chat,parent):return chat.result(HOLD)
   try:d.absent(safe_path(chat.s.w.root,name,{'.png'},must_exist=False))
   except FileExistsError:return ask(chat,parent,raw,p,goal)
   return execute(chat,parent,raw,p,goal,name,text,a['output'],progress)
  raw=text;goal=target(p,parent)
  if not goal or not d.active(chat,a,row) or not verified_output(chat,parent):return chat.result(HOLD)
  if not p.output:return ask(chat,parent,raw,p,goal)
  try:d.absent(safe_path(chat.s.w.root,p.output,{'.png'},must_exist=False))
  except FileExistsError:return chat.result(d.COLLISION,anchor=d.anchor(parent))
  return execute(chat,parent,raw,p,goal,p.output,None,None,progress)
 except (ValueError,TypeError,KeyError,OSError,RuntimeError):return chat.result(HOLD)
