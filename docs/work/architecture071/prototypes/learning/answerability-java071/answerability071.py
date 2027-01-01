"""Experimental explicit typed local structured-field answerability; no NLP/authority.
Host chooses subject/aspect/kind from the current task. Exact source data only.
"""
from dataclasses import dataclass
from decimal import Decimal,InvalidOperation
from datetime import date
import hashlib,re,secrets,time,sqlite3,unicodedata
import knowledge070 as k
from personal_memory import sensitive
from project_read import scrub

def clean(x,limit):
 return isinstance(x,str) and 0<len(x)<=limit and x==x.strip() and not any(unicodedata.category(c) in ('Cc','Cf','Cs') for c in x) and not sensitive(x) and scrub(x)==x
@dataclass(frozen=True)
class Field:
 subject:str
 aspect:str
 kind:str
 unit:str=''
 def valid(self):
  return clean(self.subject,160) and clean(self.aspect,120) and ':' not in self.aspect and self.kind in ('numeric','text','date') and (clean(self.unit,24) if self.kind=='numeric' else self.unit=='')

def value_key(value,spec):
 if not clean(value,256):raise ValueError('unsafe/malformed value')
 if spec.kind=='numeric':
  m=re.fullmatch(r'([+-]?[0-9]{1,16}(?:[.,][0-9]{1,8})?)[ \t]+'+re.escape(spec.unit),value)
  if not m:raise ValueError('unit/kind')
  return Decimal(m.group(1).replace(',','.'))
 if spec.kind=='date':
  if not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}',value):raise ValueError('date')
  return date.fromisoformat(value)
 return value

HEAD=re.compile(r'#{1,6}[ \t]+(.{1,160})')
FIELD=re.compile(r'(?:[-*][ \t]+)?([^:\r\n]{1,120}):[ \t]*(.{1,256})')
def exact_fields(path,raw,spec):
 """Strict plain Markdown heading + field lines; prose/HTML anywhere unsupported.
 Unselected field values are never interpreted nor emitted. All selected matches
 must have the expected type/unit; no inference from adjacent fields.
 """
 found=[];offset=0;selected=False;have_heading=False;fence_mark=None
 for lineno,line in enumerate(raw.splitlines(keepends=True),1):
  text=line.decode('utf-8','strict').rstrip('\r\n')
  fence=re.fullmatch(r'(`{3,}|~{3,})(.*)',text.strip())
  if fence_mark is not None:
   if fence and fence.group(1)[0]==fence_mark[0] and len(fence.group(1))>=len(fence_mark) and not fence.group(2).strip():fence_mark=None
   offset+=len(line);continue
  if fence:
   if selected:raise ValueError('unstructured selected section')
   fence_mark=fence.group(1);offset+=len(line);continue
  if any(ch in text for ch in '<>`'):raise ValueError('unsupported markup outside fence')
  heading=HEAD.fullmatch(text)
  if heading:
   have_heading=True;selected=heading.group(1).strip()==spec.subject;offset+=len(line);continue
  if text.strip():
   m=FIELD.fullmatch(text) if have_heading and not text[0].isspace() else None
   if not m:raise ValueError('unsupported plain structured document')
   label=m.group(1).strip()
   if selected and label==spec.aspect:
    val=m.group(2).rstrip(' \t');check=value_key(val,spec)
    start=offset+len(text[:m.start(2)].encode('utf-8'));end=start+len(val.encode('utf-8'))
    assert raw[start:end].decode('utf-8')==val
    found.append((check,dict(path=path,source_sha=k.sha(raw),line_start=lineno,line_end=lineno,byte_start=start,byte_end=end,span_sha=k.sha(raw[start:end]),quote=val)))
  offset+=len(line)
 if fence_mark is not None:raise ValueError('unclosed fenced block')
 return found

def held(status='hold',citations=()):return {'status':status,'answer':None,'citations':list(citations),'truth_verified':False,'execution_authority':False}

def generation(index):
 return index.db.total_changes,index.db.execute('PRAGMA data_version').fetchone()[0]

def inspect_current(index,s,spec,*,cancelled=lambda:False):
 """No reliance on top-ranked hits; verify complete current authorized Markdown manifest."""
 if type(s) is not k.Scope or s.authorized is not True or type(spec) is not Field or not spec.valid():return held()
 try:
  identity=k.scope_key(s);version=generation(index)
  if index.db.execute('SELECT manifest_sha FROM scopes WHERE project=?',(s.project,)).fetchone()!=(identity,):return held()
  if any(not p.lower().endswith('.md') for p in s.manifest):return held('unsupported')
  docs={};sections={};raws={}
  for i,path in enumerate(s.manifest):
   if cancelled():return held('cancelled')
   if sensitive(path) or scrub(path)!=path:return held()
   raw=s.reader.read(path);raws[i]=raw;docs[i]=k.sha(raw)
   for rec in k.split_sections(path,raw):
    key=(i,rec['byte_start'],rec['byte_end'])
    if key in sections:return held('stale')
    sections[key]=rec
   if len(sections)>k.MAX_SECTIONS:return held('unsupported')
  if cancelled():return held('cancelled')
  if k.scope_key(s)!=identity or dict(index.db.execute('SELECT ordinal,digest FROM source WHERE project=?',(s.project,)))!=docs:return held('stale')
  def index_rows():return list(index.db.execute('SELECT c.id,c.ordinal,c.first_line,c.last_line,c.start_byte,c.end_byte,c.span_sha,f.tokens FROM section c LEFT JOIN terms f ON f.docid=c.id WHERE c.project=? ORDER BY c.id',(s.project,)))
  captured=index_rows();seen=set()
  for _,i,l,r,start,end,d,found in captured:
   key=(i,start,end);rec=sections.get(key)
   if not rec or key in seen or (l,r,d,found)!=(rec['line_start'],rec['line_end'],rec['span_sha'],' '.join(k.keys(rec['text']))):return held('stale')
   seen.add(key)
  if seen!=set(sections):return held('stale')
  hits=[]
  for i,path in enumerate(s.manifest):
   if cancelled():return held('cancelled')
   try:hits.extend(exact_fields(path,raws[i],spec))
   except (ValueError,InvalidOperation):return held('unsupported')
  if cancelled():return held('cancelled')
  if k.scope_key(s)!=identity:return held('stale')
  # Reconfirm every manifest source after interpretation, including nonselected
  # sources that could have acquired a contradictory exact field meanwhile.
  for i,path in enumerate(s.manifest):
   if cancelled():return held('cancelled')
   if k.sha(s.reader.read(path))!=docs[i]:return held('stale')
  if cancelled():return held('cancelled')
  if generation(index)!=version or k.scope_key(s)!=identity or index.db.execute('SELECT manifest_sha FROM scopes WHERE project=?',(s.project,)).fetchone()!=(identity,) or dict(index.db.execute('SELECT ordinal,digest FROM source WHERE project=?',(s.project,)))!=docs or index_rows()!=captured:return held('stale')
  if not hits:return held('missing')
  if len(hits)>16:return held('unsupported')
  cites=[v for _,v in hits]
  if any(key!=hits[0][0] for key,_ in hits):return held('conflict',cites)
  return {'status':'document_value','answer':cites[0]['quote'],'citations':cites,'truth_verified':False,'execution_authority':False}
 except (ValueError,TypeError,KeyError,OSError,sqlite3.Error,UnicodeError,InvalidOperation,OverflowError):return held('stale')

class Session:
 """One host-owned explicit local typed selection, single-use, exact task/scope.
 Pure review uses metadata only; no old values or retrieval scores confer authority.
 """
 def __init__(self,index,context,clock=time.monotonic):self.index=index;self.context=context;self.clock=clock;self.pending=None
 def review(self,s,question,spec,*,explicit_local=False):
  self.pending=None
  if explicit_local is not True or type(s) is not k.Scope or s.authorized is not True or not clean(question,500) or type(spec) is not Field or not spec.valid():return None
  try:
   scope=k.scope_key(s);ctx=self.context()
   if not isinstance(ctx,str) or not ctx:return None
   if self.index.db.execute('SELECT manifest_sha FROM scopes WHERE project=?',(s.project,)).fetchone()!=(scope,):return None
   token=secrets.token_hex(16);self.pending=(token,scope,k.sha(question.encode()),spec,ctx,self.clock(),generation(self.index));return {'token':token,'status':'advisory_only','source_read':False,'subject':spec.subject,'aspect':spec.aspect,'kind':spec.kind,'unit':spec.unit,'execution_authority':False}
  except (ValueError,TypeError,KeyError,OSError,sqlite3.Error):return None
 def execute(self,token,s,question,spec,*,explicit_selection=False,cancelled=lambda:False):
  pending=self.pending;self.pending=None
  if explicit_selection is not True or pending is None:return held()
  try:
   t,scope,q,saved,ctx,issued,version=pending
   if token!=t or not clean(question,500) or k.sha(question.encode())!=q or spec!=saved or k.scope_key(s)!=scope or self.context()!=ctx or generation(self.index)!=version or not 0<=self.clock()-issued<=120:return held()
   result=inspect_current(self.index,s,spec,cancelled=lambda:cancelled() or self.context()!=ctx)
   return result if self.context()==ctx else held()
  except (ValueError,TypeError,KeyError,OSError,sqlite3.Error):return held()
