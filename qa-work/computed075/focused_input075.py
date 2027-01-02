"""Synthetic UI QA input guard: exact owner/field, no device operations here.
Driver must expose fresh UIAutomator XML, package foreground, complete known
form inventory via bounded scroll, and primitive seek/tap/clear/append.
No guarantee of atomic focus across UI observation and platform input command;
if possible mutation is observed after an unexpected focus change, HOLD.
"""
from dataclasses import dataclass
import re,xml.etree.ElementTree as ET
class Hold(RuntimeError):
 def __init__(self,reason,mutation_possible=False):super().__init__(reason);self.mutation_possible=mutation_possible
@dataclass(frozen=True)
class Field:
 label:str;text:str;focused:bool;bounds:tuple

def nodes(xml,pkg,known):
 try:r=ET.fromstring(xml)
 except (ET.ParseError,TypeError) as e:raise Hold('invalid UI observation') from e
 out={}
 for n in r.iter('node'):
  if n.get('package')!=pkg or n.get('class')!='android.widget.EditText':continue
  b=tuple(map(int,re.findall(r'\d+',n.get('bounds',''))));visible=len(b)==4 and b[2]>b[0] and b[3]>b[1]
  if not visible:continue
  name=n.get('content-desc','');text=n.get('text');focus=n.get('focused')
  if name not in known or name in out or text is None or focus not in ('true','false'):raise Hold('unknown, duplicate or incomplete field observation')
  out[name]=Field(name,text,focus=='true',b)
 return out

def collect(driver,pkg,known):
 if driver.owner()!=pkg:raise Hold('wrong foreground owner')
 # Inventory adapter must return only freshly observed, bounded viewport XML;
 # overlap must agree, all expected fields must be observed. No inferred fields.
 pages=driver.inventory();out={}
 if not isinstance(pages,(list,tuple)) or not 1<=len(pages)<=24:raise Hold('inventory cap')
 for xml in pages:
  for k,f in nodes(xml,pkg,known).items():
   if k in out and out[k]!=f.text:raise Hold('field value changed during inventory')
   out[k]=f.text
 if driver.owner()!=pkg or set(out)!=known:raise Hold('owner changed or incomplete inventory')
 return out

def focused(driver,pkg,known,target,expected):
 if driver.owner()!=pkg:raise Hold('wrong foreground owner')
 row=nodes(driver.observe(),pkg,known);f=row.get(target)
 if f is None or not f.focused or sum(i.focused for i in row.values())!=1:raise Hold('wrong or ambiguous focused field')
 if f.text!=expected:raise Hold('unexpected focused field value')
 if driver.owner()!=pkg:raise Hold('foreground changed')
 return f,row

def safe_enter(driver,pkg,target,value,known_empty,expected_before):
 """Returns exact observed values or fails. Never submits any form.
 `known_empty`: synthetic fixture's known empty display strings per field;
 `expected_before`: exact current expected display text for every field. This
 deliberate independent baseline is needed to detect prior wrong input.
 `value` is bounded ASCII test input distinct from the known empty display.
 """
 known=set(known_empty);mutated=False
 if not isinstance(pkg,str) or not pkg or target not in known or not 1<=len(known)<=16 or set(expected_before)!=known or any(type(v)is not str for v in expected_before.values()) or any(type(v)is not str for v in known_empty.values()) or type(value)is not str or not 1<=len(value)<=200 or not value.isascii() or any(ord(x)<32 for x in value) or value==known_empty[target]:raise Hold('invalid synthetic input contract')
 original=collect(driver,pkg,known)
 if original!=expected_before:raise Hold('observed form differs from independent baseline')
 def same_other(part):
  if any(k!=target and f.text!=original[k] for k,f in part.items()):raise Hold('non-target field changed',mutated)
 # At most 2 focus attempts and only before any text effect. Seek may scroll.
 for attempt in range(2):
  try:
   driver.seek(target)
   if driver.owner()!=pkg:raise Hold('owner changed')
   row=nodes(driver.observe(),pkg,known);f=row.get(target);same_other(row)
   if f is None or f.text!=original[target]:raise Hold('target no longer exact')
   if not f.focused:driver.tap(f.bounds)
   _,row=focused(driver,pkg,known,target,original[target]);same_other(row);break
  except Hold as e:
   # No more attempts if owner or any baseline value changed. No clear/text
   # operation has occurred yet; focus-only retry is a reversible action.
   if attempt==1 or driver.owner()!=pkg or collect(driver,pkg,known)!=original:raise Hold(str(e))
 else:raise Hold('focus not established')
 try:
  expected=original[target]
  # Clear even if display matches hint: observed hint might be a literal input.
  _,row=focused(driver,pkg,known,target,expected);same_other(row);mutated=True;driver.clear()
  expected=known_empty[target];_,row=focused(driver,pkg,known,target,expected);same_other(row)
  prefix=''
  for start in range(0,len(value),12):
   _,row=focused(driver,pkg,known,target,expected);same_other(row)
   chunk=value[start:start+12];driver.append(chunk);prefix+=chunk;expected=prefix
   _,row=focused(driver,pkg,known,target,expected);same_other(row)
  # Complete fresh inventory catches non-target modifications beyond viewport.
  after=collect(driver,pkg,known);wanted=dict(original,**{target:value})
  if after!=wanted:raise Hold('post-input complete inventory differs',True)
  return {'status':'PASS_EXACT_SYNTHETIC_FIELD_INPUT','target':target,'value':value,'observed':after,'other_fields_unchanged':True,'submitted':False}
 except Exception as e:
  # No automatic retry or rollback after potential mutation. Caller must
  # not submit and must preserve diagnostic snapshot (synthetic only).
  if isinstance(e,Hold):raise Hold(str(e),mutated or e.mutation_possible) from e
  raise Hold('driver failed after possible text mutation',mutated) from e
