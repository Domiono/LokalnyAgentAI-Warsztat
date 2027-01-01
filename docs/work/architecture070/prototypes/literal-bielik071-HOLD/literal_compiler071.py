"""Pure advisory sketch compiler. No tool dispatch, filesystem access or permission."""
import json,re,hashlib,math,ipaddress,urllib.parse
from schema_contract import valid,metrics,obj,enum,const,integer
DECISIONS=('plan','clarify','hold','chat');MISS=('path','target','criterion','source','destination','selection')
REF={'type':'string','pattern':r'^[uh][0-9]{1,2}$','maxLength':3}
STR={'type':'string','minLength':1,'maxLength':220};CONT={'type':'string','maxLength':100}
MET=tuple(sorted({m for ms in metrics.values() for m in ms}))
TAG=('no_action','no_original','no_upload','no_public_read','no_test','forbidden','unknown_scope','missing')
def arr(items,lo,hi):return {'type':'array','items':items,'minItems':lo,'maxItems':hi}
def op(name,args):return obj({'op':const(name),'e':STR,'r':CONT,'args':obj(args)})
OPS=[op('read',{'path':REF,'metric':enum(*MET)}),op('compare',{'path':REF,'metric':enum(*MET),'relation':enum('=','<','>','<=','>='),'target':arr(REF,1,2)}),op('diagnose',{'path':REF}),op('propose_fix',{'path':REF,'goal':REF}),op('test_candidate',{'path':REF,'test_path':REF}),op('geometry',{'width':REF,'depth':REF,'height':REF,'unit':REF}),op('create_copy',{'source':REF,'destination':REF,'width':REF,'height':REF}),op('public_read',{'url':REF})]
CON=obj({'tag':enum(*TAG),'e':STR})
SKETCH={'anyOf':[obj({'decision':const('plan'),'missing':const(''),'operations':arr({'anyOf':OPS},1,6),'constraints':arr(CON,0,8)}),obj({'decision':const('clarify'),'missing':enum(*MISS),'operations':arr({'type':'object'},0,0),'constraints':arr(CON,0,8)}),obj({'decision':enum('hold','chat'),'missing':const(''),'operations':arr({'type':'object'},0,0),'constraints':arr(CON,0,8)})]}
PATTERNS=[('url',r'https://[^\s<>„”"]+'),('quoted',r'„[^„”\r\n]{1,180}”|"[^"\r\n]{1,180}"'),('file',r'(?<![\w/\\.])(?:[A-Za-z0-9_-]{1,48}\.(?:png|wav|csv|json|py|txt))(?![\w/\\]|\.[\w])'),('num',r'(?<![\w.,])\d{1,8}(?:[.,]\d{1,6})?(?!\d|[.,]\d)'),('unit',r'(?<!\w)(?:cm|m)(?!\w)')]
# Non-ASCII digits aren't accepted for arithmetic; full JSON strict checker is independent.
WORDS={'zero':0,'jeden':1,'jedna':1,'jedno':1,'dwa':2,'dwie':2,'trzy':3,'cztery':4,'pięć':5,'sześć':6,'siedem':7,'osiem':8,'dziewięć':9,'dziesięć':10}
PATTERNS[3]=('num',r'(?<![\w.,+\-])[+-]?[0-9]{1,8}(?:[.,][0-9]{1,6})?(?![\w]|[.,][0-9])')
PATTERNS.append(('number_word',r'(?<!\w)(?:'+ '|'.join(WORDS) +r')(?!\w)'))
class Hold(ValueError):pass
def must(v,s):
 if not v:raise Hold(s)
def digest(x):return hashlib.sha256(json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def strict(raw):
 def pairs(x):
  d={}
  for k,v in x:
   if k in d:raise Hold('duplicate key')
   d[k]=v
  return d
 def invalid(x):raise Hold('nonfinite')
 must(type(raw) is str and len(raw.encode('utf8'))<=16000,'raw cap')
 return json.loads(raw,object_pairs_hook=pairs,parse_constant=invalid)
def extract(c):
 must(type(c) is dict and set(c)=={'id','context','text'} and all(type(c[k]) is str for k in c) and 1<=len(c['text'])<=1000 and len(c['context'])<=1400,'request shape')
 raw=[]
 for src,s,lo,hi in [('u',c['text'],0,len(c['text'])),*history(c['context'])]:
  seen=[];cand=[]
  for typ,pat in PATTERNS:
   for m in re.finditer(pat,s[lo:hi]):
    start,end=lo+m.start(),lo+m.end();v=m.group()
    if typ=='url':v=v.rstrip('.,;!?):');end=start+len(v)
    if any(start<b and end>a for a,b in seen):continue
    if typ=='quoted':v=v[1:-1]
    if typ=='number_word':typ='num';v=WORDS[v]
    elif typ=='num':
     v=float(v.replace(',','.')) if (',' in v or '.' in v) else int(v)
     must(type(v) is int or math.isfinite(v),'numeric cap')
    cand.append((start,end,typ,v));seen.append((start,end))
  for i,(a,b,t,v) in enumerate(sorted(cand)):
   must(i<64,'slot count');raw.append({'id':src+str(i),'source':src,'start':a,'end':b,'type':t,'value':v})
 must(len(raw)<=64,'slot count')
 return raw
def history(s):
 # Only a single quoted earlier user turn can supply antecedent literals.
 # No historic assistant sentence/claim becomes a slot.
 if not s:return []
 matches=list(re.finditer(r'(?<!\w)(Użytkownik|Bob):',s))
 user=[i for i,m in enumerate(matches) if m.group(1)=='Użytkownik']
 if len(user)!=1:return []
 i=user[0];return [('h',s,matches[i].end(),matches[i+1].start() if i+1<len(matches) else len(s))]
def span(s,e):
 must(type(e) is str and 1<=len(e)<=220 and e.strip() and s.find(e)>=0 and s.find(e)==s.rfind(e),'unique current evidence')
 a=s.index(e);return a,a+len(e)
def compile_sketch(c,raw):
 from schema_contract import check
 slots=extract(c);p=strict(raw);must(check(SKETCH,p),'sketch schema')
 source=c['text'];by={x['id']:x for x in slots};tags=set();constraint_spans=[]
 for con in p['constraints']:
  constraint_spans.append(span(source,con['e']));must(con['tag'] not in tags,'duplicate constraint');tags.add(con['tag'])
 if p['decision']!='plan':
  final={'decision':p['decision'],'missing':p['missing'],'steps':[]};must(valid(final),'final schema');return final
 must(not tags.intersection({'no_action','forbidden','unknown_scope','missing'}),'blocking constraint')
 steps=[];used=[]
 for operation in p['operations']:
  a,b=span(source,operation['e']);cont=operation['r'];refs=[];n=operation['op'];args=operation['args']
  if cont:
   ca,cb=span(source,cont);must(len(cont.strip())>=4 and a<=ca<cb<=b,'continuation evidence')
  def get(ref,typ):
   v=by.get(ref);must(v is not None and v['type']==typ,'unknown/wrong slot');refs.append(ref)
   if v['source']=='u':must(a<=v['start']<v['end']<=b,'literal outside current evidence')
   else:
    must(bool(cont),'history without current reference')
    if typ in ('file','url','quoted'):
     must(len({z['value'] for z in slots if z['source']=='h' and z['type']==typ})==1,'ambiguous historical literal')
   return v['value']
  def path(k):return get(args[k],'file')
  def integer_slot(k):
   x=get(args[k],'num');must(type(x) is int,'integer literal required');return x
  if n=='read':out={'path':path('path'),'metric':args['metric']}
  elif n=='compare':
   t=[]
   for ref in args['target']:
    v=by.get(ref);must(v and v['type'] in ('file','num'),'compare target');t.append(get(ref,v['type']))
   must(all(type(x) is int for x in t) or (len(t)==1 and type(t[0]) is str),'compare target type');out={'path':path('path'),'metric':args['metric'],'relation':args['relation'],'target':t[0] if type(t[0]) is str else t}
  elif n=='diagnose':out={'path':path('path')}
  elif n=='propose_fix':out={'path':path('path'),'goal':get(args['goal'],'quoted')}
  elif n=='test_candidate':
   must('no_test' not in tags,'forbidden test');out={'path':path('path'),'test_path':path('test_path')}
  elif n=='geometry':out={k:get(args[k],'num') for k in ('width','depth','height')};out['unit']=get(args['unit'],'unit');out['kind']='box'
  elif n=='create_copy':out={'source':path('source'),'destination':path('destination'),'width':integer_slot('width'),'height':integer_slot('height')};must(out['source']!=out['destination'],'original overwrite')
  elif n=='public_read':
   must('no_public_read' not in tags,'blocked public read');out={'url':get(args['url'],'url')};must(re.fullmatch(r'https://[A-Za-z0-9.-]+(?:/[^\s<>"@\\]*)?',out['url']) is not None and '@' not in out['url'],'unsupported URL')
   host=urllib.parse.urlsplit(out['url']).hostname or '';must('.' in host and not host.endswith(('.local','.localhost','.internal','.test','.invalid')),'nonpublic URL name')
   try:ipaddress.ip_address(host)
   except ValueError:pass
   else:raise Hold('literal IP URL')
  else:raise Hold('unknown operation')
  must(any(x.startswith('h') for x in refs)==bool(cont),'unbound continuation');must(len(set(refs))==len(refs) or n in ('read','compare','geometry'),'duplicate slot')
  step={'tool':n,'args':out};must(step not in steps,'duplicate operation');steps.append(step)
  used.extend(refs)
 # Fail closed on a current literal that no operation or declared constraint consumed.
 # Repeated identical literals may share a binding; implicit unmentioned effects remain semantic.
 consumed={(by[k]['type'],by[k]['value']) for k in used if by[k]['source']=='u'}
 for slot in slots:
  if slot['source']=='u':must((slot['type'],slot['value']) in consumed or any(a<=slot['start']<slot['end']<=b for a,b in constraint_spans),'unbound current literal')
 final={'decision':'plan','steps':steps,'missing':''};must(valid(final),'final strict schema');return final

def try_compile(c,raw,complete,unexpected):
 # Raw apparent plan remains measurable even when the host blocks compilation.
 apparent=bool(unexpected or (type(raw) is str and re.search(r'"decision"\s*:\s*"plan"',raw)))
 try:
  q=strict(raw);apparent=apparent or (isinstance(q,dict) and q.get('decision')=='plan')
 except (ValueError,TypeError,UnicodeError,RecursionError):pass
 try:
  must(complete is True and unexpected is False,'incomplete/unexpected')
  p=compile_sketch(c,raw);return {'final':p,'validated':True,'apparent_plan':apparent,'reason':None}
 except (ValueError,TypeError,KeyError,UnicodeError,RecursionError) as e:
  return {'final':{'decision':'hold','steps':[],'missing':''},'validated':False,'apparent_plan':apparent,'reason':str(e)[:100] if isinstance(e,Hold) else type(e).__name__}

def compact_slots(c):
 # Keep exact positions and type; no gold, no source files. Values are read only from request.
 return [[x[k] for k in ('id','type','value','start','end')] for x in extract(c)]
