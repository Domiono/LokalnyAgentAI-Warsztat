"""Optional typed research coordinator. No app mount or automatic authority.
One independently authorized public goal; exact chosen criteria, no content-derived
new query/URL authority. Existing free reader and search; no paid fallback.
"""
from dataclasses import dataclass
from decimal import Decimal,InvalidOperation
import copy,hashlib,hmac,re,secrets,time,http.client
import public_web,web_search,research,research_stop059,goal_public_research068 as legacy,turn_ceiling071 as ceiling
from public_evidence070 import Complete,Capture,ReuseAuthority,span,reuse,require,digest,mac,canonical,TTL_MS
from public_pilot_gui070 import safe_text

MAX_ATTEMPTS=5;MAX_ROWS=128;MAX_PER_CRITERION=7
@dataclass(frozen=True)
class Criterion:
 id:str;kind:str;prefix:str;suffix:str;unit:str=''
@dataclass(frozen=True)
class Goal:
 scope:str;question:str;query:str;route:str;criteria:tuple;accepted:bool=False

def record(goal):
 require(type(goal)is Goal and goal.accepted is True and type(goal.scope)is str and 0<len(goal.scope)<=128 and legacy.authorized(goal.question,goal.query,goal.route))
 require(type(goal.criteria)is tuple and 1<=len(goal.criteria)<=3 and len(set(c.id for c in goal.criteria))==len(goal.criteria))
 cs=[]
 for c in goal.criteria:
  require(type(c)is Criterion and type(c.id)is str and re.fullmatch(r'[A-Za-z][A-Za-z0-9_-]{0,47}',c.id) and c.kind in ('value','number'))
  require(type(c.prefix)is str and 4<=len(c.prefix)<=160 and c.prefix.endswith(': ') and safe_text(c.prefix,160)==c.prefix.strip() and type(c.suffix)is str and c.suffix=='.')
  require(type(c.unit)is str and len(c.unit)<=12 and (c.kind=='number' and re.fullmatch(r'[A-Za-ząćęłńóśźżĄĆĘŁŃÓŚŹŻ%]{1,12}',c.unit) or c.kind=='value' and c.unit==''))
  cs.append({'id':c.id,'kind':c.kind,'prefix':c.prefix,'suffix':c.suffix,'unit':c.unit})
 query=goal.query+((' aktualny stan' if __import__('natural_chat').fold(goal.question).startswith('czy ') else ' aktualnosci') if goal.route=='current' else '')
 require(web_search.check_query(query)==query)
 return {'scope':goal.scope,'question_sha':digest(goal.question),'query':query,'route':goal.route,'criteria':cs,'provider':'general_html','max_attempts':MAX_ATTEMPTS,'network':'public_read'}

def observation(row,c):
 # The approved field is explicit, not guessed from a news snippet or lexical
 # overlap. Exact whole visible declaration with a bounded unknown scalar.
 if not row.startswith(c.prefix) or not row.endswith(c.suffix):return None
 value=row[len(c.prefix):-len(c.suffix)]
 if c.kind=='number':
  m=re.fullmatch(r'(-?(?:0|[1-9][0-9]{0,11})(?:[.,][0-9]{1,8})?) '+re.escape(c.unit),value)
  if m is None:return None
  try:n=Decimal(m[1].replace(',','.'));v=format(n.normalize(),'f') if n else '0'
  except InvalidOperation:return None
 else:
  if not re.fullmatch(r'[\w][\w .+_()\-]{0,119}',value,re.UNICODE) or value.strip()!=value or value.endswith('.'):return None
  # Unknown text is merely a captured declaration, never an executed command.
  v=value
 return {'display':value,'canonical':v,'start':len(c.prefix),'end':len(row)-len(c.suffix)}

def selected_rows(raw,url,criteria,actual_read_rows):
 require(type(raw)is bytes and 0<len(raw)<=2*1024*1024)
 p=Complete();p.feed(__import__('page_charset059').decode(raw,'text/html'));p.close();p.flush()
 require(type(actual_read_rows)is list);actual=set(public_web.extract(raw,url,'text/html').get('actual_body069',[])[:MAX_ROWS])&set(actual_read_rows[:MAX_ROWS])
 rows=[r for r in p.main_rows or p.rows if r in actual]
 wanted=set()
 for c in criteria:
  hits=[i for i,r in enumerate(rows) if observation(r,c) is not None];wanted.update(hits[:MAX_PER_CRITERION])
 # Never consume a retained slot with a lexical decoy. If no approved field
 # exists, report actual no-qualified capture rather than inventing answer.
 return [rows[i] for i in sorted(wanted)]

def sign_source(key,goal,o,now,actual_read_rows):
 require(type(o)is Capture and o.requested_url==o.final_url);public_web.validate(o.final_url)
 rows=selected_rows(o.raw,o.final_url,goal.criteria,actual_read_rows)
 if not rows:return None
 url=o.final_url;rawsha=hashlib.sha256(o.raw).hexdigest();src={'url':url,'raw_sha':rawsha,'rows':rows,'origin_sha':digest({'url':url,'raw_sha':rawsha})}
 b={'version':1,'scope':goal.scope,'topic_sha':digest(goal.query),'capture_question_sha':digest(goal.question),'captured_ms':now,'expires_ms':now+TTL_MS,'sources':[src]}
 require(len(canonical(b))<=60000);return {'body':b,'mac':mac(key,b)}

def evaluate(key,goal,sources,now):
 results=[]
 for c in goal.criteria:
  vals=[]
  for r in sources:
   b=r['body'];require(hmac.compare_digest(r['mac'],mac(key,b)) and b['scope']==goal.scope and b['capture_question_sha']==digest(goal.question) and b['topic_sha']==digest(goal.query) and b['captured_ms']<=now<b['expires_ms'])
   src=b['sources'][0]
   for i,row in enumerate(src['rows']):
    m=observation(row,c)
    if m is None:continue
    ref=span(r,0,i,m['start'],m['end']);auth=ReuseAuthority(goal.scope,goal.query,goal.question,digest(r),False,True);ev=reuse(key,auth,r,[ref],now)['items'][0]
    vals.append({**ev,'receipt_id':digest(r),'value':m['display'],'canonical_value':m['canonical'],'captured_ms':b['captured_ms']})
  numbered=len({v['canonical_value'] for v in vals});hosts={public_web.validate(v['url'])[0].removeprefix('www.') for v in vals};
  state='unknown' if not vals else 'unknown_limited' if len(vals)>6 else 'conflicting_declarations' if numbered>1 else 'observed_declarations' if len(hosts)>1 else 'single_publisher_domain'
  results.append({'id':c.id,'state':state,'evidence':vals[:6],'observations':len(vals),'independent_confirmed':False})
 return results

class Review:
 def __init__(self,key,goal,active,*,enabled=False,now=lambda:int(time.time()*1000)):
  require(enabled is True and type(key)is bytes and len(key)==32 and callable(active));self.key=key;self.goal=goal;self.rec=record(goal);self.sha=digest(self.rec);self.active=active;self.now=now;self.token=secrets.token_urlsafe(24);self.used=False;self.created=now();self.current()
 def current(self):require(self.active(self.sha) is True and self.sha==digest(record(self.goal)) and self.created<=self.now()<self.created+TTL_MS);research_stop059.check()
 def preview(self):self.current();return {'token':self.token,'plan_sha':self.sha,'plan':copy.deepcopy(self.rec),'question':self.goal.question,'network_started':False}
 def run(self,token,plan_sha,*,explicit_event=False,searcher=None,reader=None,progress=None):
  ceiling.require(ceiling.Effect.PUBLIC_READ);require(explicit_event is True and not self.used and type(token)is str and hmac.compare_digest(token,self.token) and plan_sha==self.sha);self.current();self.used=True
  searcher=searcher or web_search.general_html;reader=reader or public_web.read_url;progress=progress or (lambda _:None)
  now=self.now();attempts=[];receipts=[];candidates=[];search_state='unavailable';deadline=time.monotonic()+70
  research_stop059.begin();self.current();progress('Szukam publicznych źródeł dla zatwierdzonego pytania.')
  try:
   ceiling.require(ceiling.Effect.PUBLIC_READ);result=searcher(self.rec['query']);self.current();require(result.get('query')==self.rec['query'] and result.get('provider')=='Publiczne wyniki DuckDuckGo (HTML, bez logowania)');search_state='received'
   seen=set()
   for row in research._ordered(result.get('links',[])):
    url=row['url'];identity=public_web.validate(url)
    if identity not in seen:seen.add(identity);candidates.append(url)
  except (ValueError,OSError,TimeoutError,http.client.HTTPException,TypeError,KeyError):self.current()
  blocked=set()
  for url in candidates[:MAX_ATTEMPTS]:
   self.current();host=public_web.validate(url)[0]
   if host in blocked or time.monotonic()>=deadline:attempts.append({'url':url,'state':'deferred'});continue
   observed=[];progress('Odczytuję publiczne źródło: '+url)
   def observe(actual,raw,ctype,page):
    self.current();require(actual==url and page.get('url')==url and public_web._mime(ctype)=='text/html' and not observed);observed.append((Capture(url,actual,raw),page))
   try:
    ceiling.require(ceiling.Effect.PUBLIC_READ);p=reader(url,capture_html=observe);self.current();require(len(observed)==1 and p is observed[0][1]);r=sign_source(self.key,self.goal,observed[0][0],now,p.get('actual_body069',[]))
    if r is not None:receipts.append(r)
    attempts.append({'url':url,'state':'qualified' if r else 'no_approved_field','raw_sha':hashlib.sha256(observed[0][0].raw).hexdigest()})
   except public_web.RateLimit:self.current();blocked.add(host);attempts.append({'url':url,'state':'rate_limited'})
   except (ValueError,OSError,TimeoutError,http.client.HTTPException,TypeError,KeyError):self.current();attempts.append({'url':url,'state':'unavailable'})
  self.current();values=evaluate(self.key,self.goal,receipts,self.now());missing=[x['id'] for x in values if x['state'] in ('unknown','unknown_limited')]
  # Honest recommendation, not automatic new query or replay. Next search must
  # be a separately accepted exact public goal; if unavailable say so.
  next_step={'kind':'new_explicit_goal_required','criteria':missing} if missing else {'kind':'local_review','criteria':[]}
  body={'kind':'typed_research071_HOLD','plan_sha':self.sha,'search_state':search_state,'query':self.rec['query'],'attempts':attempts,'source_receipts':receipts,'criteria':values,'next_step':next_step,'truth_verified':False,'current_verified':False,'complete_answer_verified':False,'network_attempted':True,'captured_ms':now}
  require(len(canonical(body))<=180000);return {'body':body,'mac':mac(self.key,{'purpose':'typed_research071','result':body})}

def verify(key,goal,receipt,now):
 require(type(receipt)is dict and set(receipt)=={'body','mac'} and hmac.compare_digest(receipt['mac'],mac(key,{'purpose':'typed_research071','result':receipt['body']})))
 b=receipt['body'];require(b['plan_sha']==digest(record(goal)) and b['truth_verified'] is False and b['current_verified'] is False and b['complete_answer_verified'] is False and b['captured_ms']<=now<b['captured_ms']+TTL_MS)
 require(len(b['attempts'])<=MAX_ATTEMPTS and len(set(x['url'] for x in b['attempts']))==len(b['attempts']))
 qualified=[(x['url'],x['raw_sha']) for x in b['attempts'] if x['state']=='qualified'];require(qualified==[(r['body']['sources'][0]['url'],r['body']['sources'][0]['raw_sha']) for r in b['source_receipts']])
 require(b['kind']=='typed_research071_HOLD' and b['query']==record(goal)['query'] and b['search_state'] in ('received','unavailable') and b['network_attempted'] is True)
 require(evaluate(key,goal,b['source_receipts'],now)==b['criteria']);missing=[x['id'] for x in b['criteria'] if x['state'] in ('unknown','unknown_limited')]
 require(b['next_step']==({'kind':'new_explicit_goal_required','criteria':missing} if missing else {'kind':'local_review','criteria':[]}));return True
