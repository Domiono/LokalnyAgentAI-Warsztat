"""HOLD: visible documentation reference with exact fragment, explicit follow.
No downloaded instruction is authority. No arbitrary crawl, model route or
private data. Same-page fragment uses retained approved raw bytes, no GET.
"""
from dataclasses import dataclass
import re,hashlib,hmac,time,copy,http.client
from urllib.parse import urljoin,urlsplit
import public_web,evidence_blocks as eb,page_charset059,research_stop059
from public_evidence070 import Capture,Complete,require,canonical,digest,mac,TTL_MS
from coordinator070 import HostGoal,goal_record,evaluate
from target_evidence070 import ActualBody,selected_rows
CAP=2*1024*1024
MAX_LINKS=64
@dataclass(frozen=True)
class Scope:
    session:str
    turn:int
    root:str
    source_url:str
    accepted:bool=False
@dataclass(frozen=True)
class Target:
    url:str
    fragment:str
    symbol:str

def scope_record(scope):
    require(type(scope)is Scope and scope.accepted is True and isinstance(scope.session,str) and 1<=len(scope.session)<=128 and type(scope.turn)is int and scope.turn>0)
    root=scope.root;url=scope.source_url
    require(root.endswith('/') and url.startswith(root) and public_web.validate(root)[0]==public_web.validate(url)[0])
    return {'session':scope.session,'turn':scope.turn,'root':root,'source_url':url}

def resolve_link(scope,href):
    scope_record(scope);require(type(href)is str and 1<=len(href)<=800 and href.isascii() and not re.search(r'[\x00-\x20\x7f\\]',href) and '?' not in href)
    u=urlsplit(urljoin(scope.source_url,href))
    require(u.fragment and re.fullmatch(r'[A-Za-z0-9_.-]{1,160}',u.fragment))
    url=u._replace(fragment='').geturl()
    require(public_web.validate(url)[0]==public_web.validate(scope.root)[0] and url.startswith(scope.root))
    return url,u.fragment

class Links(Complete):
    """Strict visible body + actual link label in the same complete row."""
    def __init__(self):
        super().__init__();self.link=None;self.completed=[];self.found=[];self.found_main=[];self.tags=0;self.overflow=False
    def flush(self):
        if not self.buf:
            self.completed=[]
            if self.link is not None:self.link['valid']=False
            return
        text=eb.clean(''.join(self.buf));truncated=self.truncated;self.buf=[];self.buf_size=0;self.truncated=False
        if self.link is not None:self.link['valid']=False
        if not truncated and 12<=len(text)<=340:
            out=self.found_main if self.main else self.found
            for href,label in self.completed:
                if text.count(label)!=1:continue
                if len(out)>=MAX_LINKS:self.overflow=True;continue
                pos=text.index(label);out.append((href,label,text,pos,pos+len(label)))
        self.completed=[]
    def handle_starttag(self,tag,attrs):
        self.tags+=1
        if not self.tags%128:research_stop059.check()
        require(len(set(k for k,_ in attrs))==len(attrs));a=dict(attrs)
        visible=not self.hidden and not eb.hidden_element(tag,a) and tag not in eb.SKIP and a.get('role') not in ('navigation','banner','contentinfo','complementary')
        if self.link is not None and (not visible or tag in eb.BLOCKS or tag=='a'):self.link['valid']=False
        super().handle_starttag(tag,attrs)
        if tag=='a' and self.link is None and visible and not self.hidden and any(x[0] in ('p','li','dd') for x in self.stack[:-1]):
            self.link={'href':a.get('href'),'parts':[],'size':0,'valid':True}
    def handle_data(self,data):
        if self.link is not None:
            c=self.link;c['size']+=len(data)
            if self.hidden or c['size']>160:c['valid']=False
            if c['valid']:c['parts'].append(data)
        super().handle_data(data)
    def handle_endtag(self,tag):
        if tag=='a' and self.link is not None:
            c=self.link;self.link=None;label=eb.clean(''.join(c['parts']))
            if c['valid'] and 3<=len(label)<=100:self.completed.append((c['href'],label))
        super().handle_endtag(tag)
    def result(self):
        self.flush();require(not self.overflow)
        return self.found_main if self.main_seen else self.found

def links(scope,observation):
    scope_record(scope);require(type(observation)is Capture and observation.requested_url==scope.source_url and observation.final_url==scope.source_url and type(observation.raw)is bytes and 0<len(observation.raw)<=CAP)
    src=page_charset059.decode(observation.raw,'text/html')
    parser=Links();parser.feed(src);parser.close();raw=parser.result()
    actual=ActualBody({x[2] for x in raw});reader=public_web.Reader();reader.body=actual;reader.feed(src);reader.close();reader.finish();actual.flush()
    observed=actual.actual_main if actual.main_seen else actual.actual
    out=[];seen=set()
    for href,label,ctx,start,end in raw:
        if ctx not in observed:continue
        try:url,frag=resolve_link(scope,href)
        except (ValueError,TypeError):continue
        identity=(url,frag,label,ctx,start,end)
        if identity in seen:continue
        seen.add(identity)
        out.append({'url':url,'fragment':frag,'label':label,'context':ctx,'start':start,'end':end,'context_sha':digest(ctx),'label_sha':digest(ctx[start:end])})
    return out[:MAX_LINKS]

def offer(key,scope,observation,now,active,*,enabled=False,explicit_event=False):
    require(enabled is True and explicit_event is True and callable(active))
    rec=scope_record(scope);require(active(digest(rec)) is True and type(now)is int and now>=0)
    rows=links(scope,observation);require(active(digest(rec)) is True)
    body={'kind':'linked_section_offer070_HOLD','scope_sha':digest(rec),'source_url':scope.source_url,'source_raw_sha':hashlib.sha256(observation.raw).hexdigest(),'captured_ms':now,'expires_ms':now+TTL_MS,'links':rows,'network_attempted':False}
    require(len(canonical(body))<=70000)
    return {'body':body,'mac':mac(key,{'purpose':'linked_section_offer070','result':body})}

class Follow:
    """One explicit host-approved selected link, local or exact one-page read."""
    def __init__(self,key,scope,source,offer_receipt,index,question,symbol,criteria,active,*,enabled=False,now=lambda:int(time.time()*1000)):
        require(enabled is True and callable(active));self.key=key;self.scope=scope;self.source=source;self.active=active;self.now=now;self.used=False
        rec=scope_record(scope);self.scope_sha=digest(rec);require(active(self.scope_sha) is True)
        b=offer_receipt['body'];require(hmac.compare_digest(offer_receipt['mac'],mac(key,{'purpose':'linked_section_offer070','result':b})))
        require(b['scope_sha']==self.scope_sha and b['source_url']==scope.source_url and b['source_raw_sha']==hashlib.sha256(source.raw).hexdigest() and b['captured_ms']<=now()<b['expires_ms']==b['captured_ms']+TTL_MS)
        require(b['links']==links(scope,source) and type(index)is int and 0<=index<len(b['links']))
        self.link=copy.deepcopy(b['links'][index]);self.offer_sha=digest(offer_receipt);self.expiry=b['expires_ms']
        require(type(symbol)is str and re.fullmatch(r'[A-Za-z][A-Za-z0-9_.]{2,100}',symbol) and re.search(r'(?<![A-Za-z0-9_])'+re.escape(symbol)+r'(?![A-Za-z0-9_])',question))
        self.target=Target(self.link['url'],self.link['fragment'],symbol)
        self.goal=HostGoal(scope.session,question,'explicit_linked_document070',criteria,(self.target.url,),True)
        self.record={'scope_sha':self.scope_sha,'offer_sha':self.offer_sha,'link':self.link,'goal':goal_record(self.goal),'fragment':self.target.fragment,'symbol':symbol}
        self.sha=digest(self.record)
    def current(self):
        require(self.active(self.scope_sha) is True and self.now()<self.expiry);research_stop059.check()
    def preview(self):
        self.current();return {'plan':copy.deepcopy(self.record),'plan_sha':self.sha,'network_required':self.target.url!=self.scope.source_url}
    def run(self,plan_sha,*,explicit_event=False,reader=None):
        require(explicit_event is True and not self.used and plan_sha==self.sha and digest(self.record)==self.sha and self.target.url==self.link['url'] and self.target.fragment==self.link['fragment']);self.current();self.used=True
        network=self.target.url!=self.scope.source_url;attempted=False
        try:
            if network:
                # The caller supplies only the existing trusted public host
                # reader after an exact explicit URL approval. No fallback.
                require(callable(reader));observed=[]
                def record(actual,raw,ctype,page):
                    self.current();require(not observed and actual==self.target.url and page.get('url')==actual and public_web._mime(ctype)=='text/html')
                    observed.append(Capture(actual,actual,raw))
                attempted=True;page=reader(self.target.url,capture_html=record);self.current();require(len(observed)==1 and page.get('url')==self.target.url);o=observed[0]
            else:o=self.source
            rows=selected_rows(o.raw,self.target,self.goal.criteria);require(bool(rows));self.current()
            rawsha=hashlib.sha256(o.raw).hexdigest();at=self.now()
            src={'url':self.target.url,'raw_sha':rawsha,'rows':rows,'origin_sha':digest({'url':self.target.url,'raw_sha':rawsha})}
            b={'version':1,'scope':self.goal.scope,'topic_sha':digest(self.goal.topic),'capture_question_sha':digest(self.goal.question),'captured_ms':at,'expires_ms':at+TTL_MS,'sources':[src]}
            r={'body':b,'mac':mac(self.key,b)}
            values=evaluate(self.key,self.goal,[r],at)
            out={'kind':'linked_section070_HOLD','plan_sha':self.sha,'prior_reference':self.link,'original_source_raw_sha':hashlib.sha256(self.source.raw).hexdigest(),'source_receipt':r,'criteria':values,'network_attempted':attempted,'truth_verified':False}
            require(len(canonical(out))<=160000);self.current();return {'body':out,'mac':mac(self.key,{'purpose':'linked_section070','result':out})}
        except (ValueError,TypeError,OSError,http.client.HTTPException):
            self.current()
            out={'kind':'linked_section070_HOLD','plan_sha':self.sha,'prior_reference':self.link,'source_receipt':None,'criteria':[],'state':'missing_observation','network_attempted':attempted,'truth_verified':False}
            return {'body':out,'mac':mac(self.key,{'purpose':'linked_section070','result':out})}
