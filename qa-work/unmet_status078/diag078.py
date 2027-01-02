"""Diagnostic-only synthetic emulator QA. Fixed categorical trace, never raw XML/screen/log."""
import json,re,time,xml.etree.ElementTree as ET
from pathlib import Path
from collections import deque
APP='pl.localagent.ai.bob'
PICKERS={'com.google.android.documentsui','com.android.documentsui'}
ALLOWED={APP}|PICKERS
CODES={'AssertionError','RuntimeError','TimeoutExpired','CalledProcessError','ValueError','KeyError','ParseError','IndexError','TypeError','OSError'}
def exc_code(e):return type(e).__name__ if type(e).__name__ in CODES else 'OTHER'
class Trace:
 def __init__(self,path):
  self.path=Path(path);self.events=deque(maxlen=150);self.seq=0;self.last={}
 def record(self,phase,event,**values):
  if not re.fullmatch(r'(?:A[0-9]{3}(?:_[0-9]+)?|W[0-9]{3}(?:_[0-9]+)?|INPUT|OWNER|VISIBLE|START|CASE|COMMAND|FINISH|PREFS|PAIR|TAP|DUMP)',phase):raise AssertionError('bad fixed phase')
  if event not in ('BEGIN','PASS','HOLD','OBSERVE','RETRY'):raise AssertionError('bad fixed event')
  if not set(values)<= {'code','owner','matches','enabled','stable','case','error','field'}:raise AssertionError('bad trace key')
  for k,v in values.items():
   if k in ('matches',):assert type(v)is int and 0<=v<=3
   elif k in ('enabled','stable','field'):assert type(v)is bool
   elif k in ('code','error'):assert v in CODES|{'OTHER','FALSE','TIMEOUT','FOREIGN','DUPLICATE','STALE','MISSING','NONE'}
   elif k=='owner':assert v in ('BOB','PICKER','OTHER','AMBIGUOUS')
   elif k=='case':assert v in ('INIT','P01','P02','P03','P04','N01','N02','N03','N04')
  self.seq+=1;self.events.append(dict(seq=self.seq,phase=phase,event=event,**values))
  self.path.parent.mkdir(parents=True,exist_ok=True)
  raw=json.dumps({'seq':self.seq,'recent':list(self.events)},sort_keys=True,separators=(',',':'))+'\n'
  assert len(raw.encode())<=32768
  self.path.write_text(raw,encoding='utf-8')
 def check(self,phase,predicate):
  self.record(phase,'BEGIN')
  try:
   if not predicate():self.record(phase,'HOLD',code='FALSE');raise AssertionError('diagnostic predicate')
  except Exception as e:
   if self.events[-1]['event']!='HOLD' or self.events[-1]['phase']!=phase:self.record(phase,'HOLD',code=exc_code(e))
   raise
  self.record(phase,'PASS')
 def observe(self,owner,count=None,enabled=None):
  self.last={'owner':owner}
  if count is not None:self.last['matches']=min(3,count)
  if enabled is not None:self.last['enabled']=bool(enabled)
def owner_class(pkg):return 'BOB' if pkg==APP else 'PICKER' if pkg in PICKERS else 'AMBIGUOUS' if pkg is None else 'OTHER'
def bounds(n):
 m=re.fullmatch(r'\[(\d+),(\d+)\]\[(\d+),(\d+)\]',n.get('bounds',''))
 return tuple(map(int,m.groups())) if m else ()
def visible(n):
 b=bounds(n);return len(b)==4 and 0<=b[0]<b[2] and 0<=b[1]<b[3] and n.get('visible-to-user','true')!='false' 
def exact_nodes(root,label,packages):
 return [n for n in root.iter('node') if n.get('package') in packages and visible(n) and n.get('enabled')=='true' and n.get('clickable')=='true' and label.casefold() in (n.get('text','').casefold(),n.get('content-desc','').casefold())]
def edit_nodes(root):
 return [n for n in root.iter('node') if n.get('package')==APP and visible(n) and n.get('class')=='android.widget.EditText' and n.get('enabled')=='true' and n.get('clickable')=='true']
def signature(n):
 return tuple(n.get(k,'') for k in ('package','class','resource-id','text','content-desc','bounds','enabled'))
def fresh_match(root,old,owner):
 if owner!=APP or old.get('package')!=APP:return None
 matches=[n for n in root.iter('node') if visible(n) and signature(n)==signature(old)]
 if old.get('class')=='android.widget.EditText' and len(edit_nodes(root))!=1:return None
 return matches[0] if len(matches)==1 and matches[0].get('enabled')=='true' else None
class UI:
 def __init__(self,adb,owner,trace,dump_once):
  self.adb=adb;self.owner=owner;self.trace=trace;self.dump_once=dump_once
 def dump(self):
  # Proven exact android_controls._dump_once path; only synthetic disposable guest.
  # No nested sh -c precheck, no raw host persistence or screenshots.
  self.trace.record('DUMP','BEGIN')
  try:
   raw=self.dump_once()
   if not isinstance(raw,str) or len(raw.encode('utf-8'))>1024*1024:raise RuntimeError('bounded XML')
  except Exception as e:
   self.trace.record('DUMP','HOLD',code=exc_code(e));raise
  self.trace.record('DUMP','PASS');return raw
 def wait(self,phase,predicate,timeout=120):
  self.trace.record(phase,'BEGIN');until=time.monotonic()+timeout;error='NONE'
  while time.monotonic()<until:
   try:
    self.trace.last={};root=ET.fromstring(self.dump());self.trace.record('OWNER','BEGIN')
    try:pkg=self.owner()
    except Exception as e:self.trace.record('OWNER','HOLD',code=exc_code(e));raise
    self.trace.record('OWNER','PASS',owner=owner_class(pkg));self.trace.observe(owner_class(pkg))
    if pkg not in ALLOWED:
     self.trace.observe(owner_class(pkg));error='FOREIGN'
    else:
     v=predicate(root)
     if isinstance(v,ET.Element) and v.get('class')=='android.widget.EditText':
      ns=edit_nodes(root);self.trace.observe(owner_class(pkg),len(ns),v.get('enabled')=='true')
      if len(ns)!=1 or ns[0] is not v:v=None
     if v is not None and v is not False:
      self.trace.record(phase,'PASS',**self.trace.last);return v
   except Exception as e:error=exc_code(e)
   time.sleep(2)
  self.trace.record(phase,'HOLD',error=error,code='TIMEOUT',**self.trace.last)
  raise RuntimeError('Expected UI not found')
 def input_wait(self,predicate,timeout=120):
  import sys
  # Exact pinned android_input065 helper call sites, not arbitrary path text.
  line=sys._getframe(1).f_lineno
  phase={16:'W216',19:'W219',24:'W224',36:'W236'}.get(line,'INPUT')
  return self.wait(phase,predicate,timeout)
 def input_adb(self,*args,**kwargs):
  if args[:2]==('shell','input'):
   self.trace.check('INPUT',lambda:self.owner()==APP)
  return self.adb(*args,**kwargs)
 def node(self,label):
  # Only the existing submit label; no substring fallback or foreign action.
  if label!='↑':raise AssertionError('unexpected helper label')
  def pred(root):
   pkg=self.owner();nodes=exact_nodes(root,label,{APP});self.trace.observe(owner_class(pkg),len(nodes),len(nodes)==1 and nodes[0].get('enabled')=='true')
   return nodes[0] if pkg==APP and len(nodes)==1 else None
  return self.wait('INPUT',pred)
 def tap(self,n):
  self.trace.record('TAP','BEGIN');root=ET.fromstring(self.dump());pkg=self.owner();m=fresh_match(root,n,pkg)
  self.trace.check('TAP',lambda:m is not None and self.owner()==APP)
  x,y,X,Y=bounds(m);self.adb('shell','input','tap',str((x+X)//2),str((y+Y)//2))
  self.trace.record('TAP','PASS',owner='BOB',stable=True,enabled=True)
 def capture(self,_):self.trace.record('INPUT','RETRY')
