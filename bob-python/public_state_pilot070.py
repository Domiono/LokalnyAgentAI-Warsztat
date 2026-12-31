"""Feature-OFF State-owned direct public read provider. No UI/registry route.
Trusted host only, explicit two-URL selection, durable capture receipts; no automatic replay.
"""
from dataclasses import dataclass
import http.client,hmac,secrets,threading,time
import public_web,direct_compare055,research_stop059,goal_public_research068 as old
from personal_memory import sensitive
from project_read import scrub
from natural_chat import fold
from public_evidence070 import Capture,CaptureAuthority,body,capture,digest,mac,canonical,require
from coordinator070 import HostGoal,goal_record,evaluate
from auth070 import Auth
from controller070 import Store
ACTIVE='public_capture_state070_HOLD'
DOMAIN=b'BobAI/public-capture-state070/1\0'
TTL=600000
@dataclass(frozen=True)
class Binding:
    turn:int
    scope:str
    generation:int
    goal_sha:str

def authorize_goal(goal,binding):
    g=goal_record(goal)
    require(type(binding)is Binding and type(binding.turn)is int and binding.turn>0 and type(binding.generation)is int and binding.generation>=0 and binding.goal_sha==digest(g) and binding.scope==goal.scope)
    q=goal.question;route=direct_compare055.requested(q)
    require(1<=len(q)<=350 and not sensitive(q) and scrub(q)==q and old.VETO.search(fold(q)) is None and old.VETO.search(fold(goal.topic)) is None and not old.address_lookup(q,goal.topic) and not any(ord(c)<32 for c in q))
    require(route is not None and tuple(route[:2])==goal.urls and route[2]==goal.topic and len(set(goal.urls))==2)
    return g

def read_one(key,goal,url,now):
    observed=[]
    def record(actual,raw,ctype,page):
        require(actual==url and page.get('url')==url and public_web._mime(ctype)=='text/html' and not observed)
        rows=body(raw,url);require(bool(rows) and all(x in page.get('actual_body069',[]) for x in rows))
        observed.append(Capture(url,actual,raw))
    page=public_web.read_url(url,capture_html=record)
    require(len(observed)==1 and page.get('url')==url)
    return capture(key,CaptureAuthority(goal.scope,goal.question,goal.topic,(url,),True),observed,now())

def check_capture(key,goal,url,r,now):
    require(type(r)is dict and set(r)=={'body','mac'} and type(r['mac'])is str)
    b=r['body'];require(hmac.compare_digest(r['mac'],mac(key,b)) and b['version']==1 and b['scope']==goal.scope and b['topic_sha']==digest(goal.topic) and b['capture_question_sha']==digest(goal.question))
    require(type(b['captured_ms'])is int and b['captured_ms']<=now<b['expires_ms'] and b['expires_ms']==b['captured_ms']+TTL and len(b['sources'])==1)
    s=b['sources'][0];require(s['url']==url and s['origin_sha']==digest({'url':url,'raw_sha':s['raw_sha']}) and 1<=len(s['rows'])<=24 and all(type(x)is str and 3<=len(x)<=340 for x in s['rows']))
    return r

class PublicReadPilot:
    """Single owning State worker. cancel() can signal any thread; no API registration."""
    def __init__(self,state,key=None,*,enabled=False,now=lambda:int(time.time()*1000),active=None):
        require(type(enabled)is bool)
        self.state=state;self.chat=state.chat;self.enabled=enabled;self.key=key;self.now=now;self.active=active
        self.pending=None;self.signal=threading.Event();self.gate=threading.RLock();self.busy=False
        if enabled:
            require(type(key)is bytes and len(key)==32 and callable(active));self.auth=Auth(key,DOMAIN)
    def current(self,goal,binding):
        require(self.enabled is True and self.active(binding) is True)
        g=authorize_goal(goal,binding);require(self.chat.project_key()==binding.scope)
        row=self.chat.db.execute('SELECT id,role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 1').fetchone()
        require(row is not None and row==(binding.turn,'user',goal.question,0))
        return g
    def store(self):return Store(self.chat,self.auth,ACTIVE)
    def load(self,goal,binding):
        g=self.current(goal,binding);raw=self.store().load()
        if raw is None:return raw,None
        row=self.auth.open(raw)
        require(set(row)=={'session','turn','generation','scope','goal_sha','created_ms','phase','slots'} and row['turn']==binding.turn and row['generation']==binding.generation and row['scope']==binding.scope and row['goal_sha']==binding.goal_sha and row['phase'] in ('running','paused','done') and type(row['created_ms'])is int and row['created_ms']<=self.now()<row['created_ms']+TTL)
        require(type(row['slots'])is list and [s['url'] for s in row['slots']]==list(goal.urls))
        for s in row['slots']:
            require(set(s)=={'url','state','attempts','receipt'} and s['state'] in ('ready','reading','captured','unavailable','interrupted') and type(s['attempts'])is int and 0<=s['attempts']<=2)
            if s['state']=='captured':require(s['attempts']>=1);check_capture(self.key,goal,s['url'],s['receipt'],self.now())
            else:require(s['receipt'] is None and (s['attempts']==0 if s['state']=='ready' else s['attempts']>=1))
        return raw,row
    def save(self,old,row):
        require(self.store().cas(old,self.auth.seal(row)))
        return self.auth.seal(row)
    def cancel(self):
        with self.gate:self.signal.set()
    def before_legacy_turn(self):
        self.cancel();self.pending=None
        if self.enabled and not self.busy:
            with self.chat.db:self.chat.db.execute('DELETE FROM chat_options WHERE name=?',(ACTIVE,))
    def prepare(self,goal,binding,*,explicit_event=False,retry=False):
        if not self.enabled:return None
        require(explicit_event is True and not self.busy)
        g=self.current(goal,binding)
        raw,row=self.load(goal,binding)
        if retry:
            require(row is not None)
            urls=tuple(s['url'] for s in row['slots'] if s['state']!='captured' and s['attempts']<2)
        else:
            require(row is None)
            urls=goal.urls
        require(bool(urls))
        token=secrets.token_urlsafe(24)
        self.pending=(token,binding,raw,urls,self.now()+120000)
        return {'status':'awaiting_approval','token':token,'goal_sha':binding.goal_sha,'urls':list(urls),'network_started':False}
    def select(self,goal,binding,token,*,explicit_network=False,progress=None,cancelled=lambda:False):
        require(self.enabled is True and explicit_network is True and not self.busy and self.pending is not None)
        chosen,b,prev,urls,expiry=self.pending
        require(type(token)is str and hmac.compare_digest(token,chosen) and b==binding and self.now()<=expiry)
        self.pending=None
        raw,row=self.load(goal,binding);require(raw==prev)
        if row is None:
            row={'session':secrets.token_hex(16),'turn':binding.turn,'generation':binding.generation,'scope':binding.scope,'goal_sha':binding.goal_sha,'created_ms':self.now(),'phase':'paused','slots':[{'url':u,'state':'ready','attempts':0,'receipt':None} for u in goal.urls]}
            # initial explicit selection persists before any HTTP
            raw=self.save(raw,row)
        else:
            require(tuple(s['url'] for s in row['slots'] if s['state']!='captured' and s['attempts']<2)==urls)
        with self.gate:self.signal.clear()
        self.busy=True
        attempted=False
        try:
            def stopped():return self.signal.is_set() or cancelled()
            if not stopped():research_stop059.begin()
            for s in row['slots']:
                if s['url'] not in urls:continue
                if stopped():break
                self.current(goal,binding);research_stop059.check()
                require(s['state']!='captured' and s['attempts']<2)
                s.update(state='reading',attempts=s['attempts']+1);row['phase']='running';raw=self.save(raw,row)
                if progress:progress({'url':s['url'],'state':'reading','attempt':s['attempts']})
                if stopped():s['state']='interrupted';row['phase']='paused';raw=self.save(raw,row);break
                self.current(goal,binding)
                try:
                    attempted=True
                    r=read_one(self.key,goal,s['url'],self.now)
                    self.current(goal,binding);research_stop059.check()
                    if stopped():s['state']='interrupted'
                    else:s.update(state='captured',receipt=check_capture(self.key,goal,s['url'],r,self.now()))
                except research_stop059.Cancelled:
                    self.current(goal,binding);s['state']='interrupted';row['phase']='paused';raw=self.save(raw,row);break
                except (ValueError,OSError,TimeoutError,http.client.HTTPException,TypeError):
                    self.current(goal,binding);s['state']='unavailable'
                row['phase']='paused';raw=self.save(raw,row)
                if progress:progress({'url':s['url'],'state':s['state'],'attempt':s['attempts']})
            self.current(goal,binding)
            row['phase']='done' if all(s['state']=='captured' or s['attempts']>=2 and s['state']!='reading' for s in row['slots']) else 'paused'
            raw=self.save(raw,row);return self.view(goal,binding,row,network_started=attempted)
        except research_stop059.Cancelled:
            self.current(goal,binding)
            for s in row['slots']:
                if s['state']=='reading':s['state']='interrupted'
            row['phase']='paused';raw=self.save(raw,row);return self.view(goal,binding,row,network_started=attempted)
        finally:self.busy=False
    def recover(self,goal,binding,*,explicit_event=False):
        require(self.enabled is True and explicit_event is True and not self.busy)
        _,row=self.load(goal,binding);require(row is not None)
        # No public reads, no automatic retry/replay; interrupted state visible.
        return self.view(goal,binding,row,network_started=False)
    def view(self,goal,binding,row,network_started):
        self.current(goal,binding)
        captures=[check_capture(self.key,goal,s['url'],s['receipt'],self.now()) for s in row['slots'] if s['state']=='captured']
        cs=evaluate(self.key,goal,captures,self.now())
        text=['Zachowane odczyty: deklaracje źródeł, nie potwierdzone fakty.']
        links=[];cards=[];limited=False
        for c in cs:
            text.append(c['id']+': '+{'unknown':'brak odczytanego dowodu','unknown_limited':'za wiele kontekstów do pewnego porównania','observed_context_only':'odczytany kontekst','conflicting_declarations':'sprzeczne deklaracje'}[c['state']])
            for ev in c['evidence']:
                line='„'+ev['context']+'” — '+ev['url']
                if sum(len(x)+1 for x in text)+len(line)>7400:limited=True;continue
                text.append(line)
                links.append({'criterion':c['id'],'url':ev['url'],'ref':ev['ref'],'receipt_id':ev['receipt_id']});cards.append({'criterion':c['id'],'url':ev['url'],'context':ev['context']})
        if limited:text.append('Nie wszystkie zachowane cytaty mieszczą się w podglądzie; nie traktuj go jako pełnego rozstrzygnięcia.')
        slots=[{'url':s['url'],'state':'interrupted' if s['state']=='reading' else s['state'],'attempts':s['attempts']} for s in row['slots']]
        retry=[s['url'] for s in row['slots'] if s['state']!='captured' and s['attempts']<2]
        return {'status':'inconclusive' if row['phase']=='done' else 'paused','truth_verified':False,'network_attempted':network_started,'answer':'\n'.join(text),'source_cards':cards,'session':row['session'],'slots':slots,'retry_urls':retry,'anchor':{'kind':'public_capture070_HOLD','status':'inconclusive','truth_verified':False,'goal_sha':binding.goal_sha,'session':row['session'],'receipt_id':digest(row),'source_refs':links}}
