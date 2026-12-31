from dataclasses import dataclass
import hmac
from public_evidence070 import Capture,CaptureAuthority,ReuseAuthority,capture,reuse,span,digest,mac,canonical,require
from research_checks059 import _measure
import public_web
import controller070 as reg
@dataclass(frozen=True)
class Criterion:
 id:str;kind:str;text:tuple
@dataclass(frozen=True)
class HostGoal:
 scope:str;question:str;topic:str;criteria:tuple;urls:tuple;accepted:bool=False
def goal_record(goal):
 require(type(goal)is HostGoal and goal.accepted is True)
 require(all(type(s)is str and 0<len(s)<=600 for s in (goal.scope,goal.question,goal.topic)))
 require(type(goal.criteria)is tuple and 1<=len(goal.criteria)<=3 and type(goal.urls)is tuple and 1<=len(goal.urls)<=3 and len(set(goal.urls))==len(goal.urls))
 rows=[]
 for c in goal.criteria:
  require(type(c)is Criterion and reg.valid_name(c.id) and c.kind in ('literal','measure') and type(c.text)is tuple)
  require(len(c.text)==(1 if c.kind=='literal' else 3) and all(type(v)is str and len(v)<=300 for v in c.text) and (bool(c.text[0]) if c.kind=='literal' else bool(c.text[1]) and bool(c.text[0] or c.text[2])))
  require(not any(x['id']==c.id for x in rows));rows.append({'id':c.id,'kind':c.kind,'text':list(c.text)})
 for url in goal.urls:public_web.validate(url)
 return {'scope':goal.scope,'question_sha':digest(goal.question),'topic_sha':digest(goal.topic),'criteria':rows,'urls':list(goal.urls)}
def matches(row,c):
 if c.kind=='literal':
  n=row.find(c.text[0]);return (n,n+len(c.text[0]),None) if n>=0 else None
 m=_measure(row)
 if m is None or m[0]!=c.text:return None
 return (0,len(row),m[1])
def evaluate(key,goal,sources,now_ms):
 values=[]
 for c in goal.criteria:
  observations=[]
  for r in sources:
   s=r['body']['sources'][0]
   for i,row in enumerate(s['rows']):
    m=matches(row,c)
    if m is None:continue
    u=ReuseAuthority(goal.scope,goal.topic,goal.question,digest(r),False,True);ref=span(r,0,i,m[0],m[1]);out=reuse(key,u,r,[ref],now_ms)
    observations.append((out['items'][0],digest(r),m[2]))
  distinct={m[2] for m in observations if m[2] is not None}
  state='unknown' if not observations else 'unknown_limited' if len(observations)>6 else 'conflicting_declarations' if len(distinct)>1 else 'observed_context_only'
  evidence=[{**item,'receipt_id':rid} for item,rid,_ in observations[:6]];values.append({'id':c.id,'state':state,'evidence':evidence})
 return values
def coordinate(key,goal,fixtures,now_ms,*,enabled=False):
 if enabled is not True:return None
 record=goal_record(goal);require(type(fixtures)is dict and set(fixtures)<=set(goal.urls));sources=[];attempts=[]
 for url in goal.urls:
  o=fixtures.get(url)
  if o is None:attempts.append({'url':url,'state':'missing_capture'});continue
  require(type(o)is Capture and o.requested_url==url and o.final_url==url)
  try:
   r=capture(key,CaptureAuthority(goal.scope,goal.question,goal.topic,(url,),True),[o],now_ms);sources.append(r);attempts.append({'url':url,'state':'body_captured'})
  except (ValueError,TypeError):attempts.append({'url':url,'state':'body_unavailable'})
 values=evaluate(key,goal,sources,now_ms)
 payload={'goal_sha':digest(record),'scope':goal.scope,'question_sha':record['question_sha'],'criteria':values,'attempts':attempts,'source_receipts':sources,'truth_verified':False,'completion':'all_criteria_observed' if all(x['state'] in ('observed_context_only','conflicting_declarations') for x in values) else 'missing_criteria','captured_ms':now_ms};require(len(canonical(payload))<=110000)
 return {'body':payload,'mac':mac(key,{'purpose':'coordinator070','result':payload})}
def verify_saved(key,goal,receipt,now_ms):
 require(type(receipt)is dict and set(receipt)=={'body','mac'})
 b=receipt['body'];record=goal_record(goal)
 require(type(b)is dict and type(receipt['mac'])is str and len(canonical(b))<=110000 and hmac.compare_digest(receipt['mac'],mac(key,{'purpose':'coordinator070','result':b})))
 require(b['truth_verified'] is False and b['goal_sha']==digest(record) and b['scope']==record['scope'] and b['question_sha']==record['question_sha'] and b['captured_ms']<=now_ms<b['captured_ms']+600000)
 require(len(b['attempts'])==len(goal.urls) and [r['url'] for r in b['attempts']]==list(goal.urls))
 found=[]
 for receipt_item in b['source_receipts']:
  rb=receipt_item['body']
  require(hmac.compare_digest(receipt_item['mac'],mac(key,rb)) and rb['scope']==record['scope'] and rb['topic_sha']==record['topic_sha'] and rb['capture_question_sha']==record['question_sha'] and rb['captured_ms']==b['captured_ms'] and rb['expires_ms']==rb['captured_ms']+600000 and len(rb['sources'])==1)
  found.append(rb['sources'][0]['url'])
 require(found==[r['url'] for r in b['attempts'] if r['state']=='body_captured'] and all(r['state'] in ('body_captured','body_unavailable','missing_capture') for r in b['attempts']))
 expected=evaluate(key,goal,b['source_receipts'],now_ms)
 require(expected==b['criteria'] and b['completion']==('all_criteria_observed' if all(x['state'] in ('observed_context_only','conflicting_declarations') for x in expected) else 'missing_criteria'))
 return True
def render(key,goal,receipt,now_ms):
 require(verify_saved(key,goal,receipt,now_ms));b=receipt['body'];lines=['Odczytane materiały: nie potwierdziłem prawdziwości ani kompletnej odpowiedzi.']
 for c in b['criteria']:
  lines.append(c['id']+': '+{'unknown':'brak odczytanego dowodu','unknown_limited':'zbyt wiele kontekstów do pewnego porównania','conflicting_declarations':'sprzeczne deklaracje w tym samym kontekście','observed_context_only':'odczytany kontekst, nie potwierdzony fakt'}[c['state']])
  for ev in c['evidence']:lines.append('„'+ev['context']+'” — '+ev['url'])
 return '\n'.join(lines)
PUBLIC_META=reg.metadata('public_research070','Public evidence: host authority required; disabled',reg.obj({'goal_sha':reg.string(64)}),effect='public_read',availability='unavailable',verifier='public_evidence')
def public_tool():
 def forbidden(*_):raise ValueError('public_read unavailable')
 return reg.Tool(PUBLIC_META,lambda *_:False,forbidden,lambda *_:False,lambda *_:False)
