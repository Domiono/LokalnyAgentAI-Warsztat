"""HOLD: host-authorized source discovery, bounded quote capture, no model authority.
No app entry point, no automatic dispatch, no changes to legacy routes.
Existing Sphinx inventory/public search are candidate locators, not evidence.
"""
from dataclasses import dataclass
import http.client,hmac,time,re,zlib
from urllib.parse import urljoin
import docs_discovery,web_search,public_web,research_stop059,goal_public_research068 as legacy
from public_evidence070 import require,digest,mac,canonical
from coordinator070 import HostGoal,Criterion,goal_record,matches,evaluate
from public_state_pilot070 import read_one,check_capture

@dataclass(frozen=True)
class Plan:
    scope:str
    turn:int
    generation:int
    question:str
    query:str
    route:str
    criteria:tuple
    accepted:bool=False

def plan_record(p):
    require(type(p) is Plan and p.accepted is True and type(p.scope) is str and 0<len(p.scope)<=128)
    require(type(p.turn) is int and p.turn>0 and type(p.generation) is int and p.generation>=0)
    require(legacy.authorized(p.question,p.query,p.route))
    # Reuse actual typed criterion validator without granting any URL authority.
    g=HostGoal(p.scope,p.question,p.query,p.criteria,('https://example.org/',),True)
    rec=goal_record(g)
    return {k:v for k,v in rec.items() if k!='urls'}|{'turn':p.turn,'generation':p.generation,'route':p.route}

def choose(result, *, allowed_roots=(), seen=()):
    require(type(result) is dict and type(result.get('links')) is list)
    candidates=[];keys=set(seen)
    for row in result['links'][:5]:
        try:
            u=row['url'];identity=public_web.validate(u)
            if allowed_roots and not any(u.startswith(r) for r in allowed_roots):continue
            if identity in keys:continue
            keys.add(identity);candidates.append(u)
        except (ValueError,TypeError,KeyError):continue
    return candidates

def official_candidates(question,query):
    """Reuse actual bounded Sphinx transport/parser; add object-level exact lookup.

    Existing inventory search skips py:method/py:class and penalizes Godot
    class pages. New object scoring is generic, not a table of questions.
    """
    import research
    # Prefer identifiers explicitly present in the user's own question, never
    # expanded from downloaded text. CamelCase, dotted and underscore names.
    symbols={x.lower() for x in re.findall(r"(?<![\w])(?:[A-Za-z][A-Za-z0-9]*(?:[._][A-Za-z0-9_]+)+|[A-Za-z]+[A-Z][A-Za-z0-9]*|[A-Za-z]+[0-9][A-Za-z0-9]*)",question)}
    terms=research._terms(query)
    vals=[];roots=[]
    for _,root in docs_discovery.selected_roots(query):
        research_stop059.check()
        try:
            final,raw=docs_discovery.fetch(root)
            if public_web.validate(final)[0]!=public_web.validate(root)[0]:continue
            base=docs_discovery.inventory(final,raw)
            ranked={r['url']:(1,r['label']) for r in docs_discovery.select(base,query)}
            for i,line in enumerate(docs_discovery._lines(raw,docs_discovery._header_end(raw))):
                if not i%128:research_stop059.check()
                m=docs_discovery._ENTRY.fullmatch(line)
                if not m:continue
                name,kind,_,location,display=m.groups()
                if not kind.startswith(('py:','gd:','cpp:','std:')):continue
                words=set(re.findall(r'[a-z0-9]+',name.lower()+' '+display.lower()))
                terminal=name.lower().rsplit('.',1)[-1]
                exact_symbol=any(x==name.lower() or x==terminal or x in words for x in symbols)
                overlap=terms&words
                if not exact_symbol and len(overlap)<2:continue
                if location.endswith('$'):location=location[:-1]+name
                u=urljoin(final,location.partition('#')[0])
                try:
                    host,path=public_web.validate(u)
                    if host!=public_web.validate(final)[0] or not u.startswith(final) or not path.endswith('.html'):continue
                except ValueError:continue
                score=100*int(exact_symbol)+len(overlap)*4
                if u not in ranked or ranked[u][0]<score:ranked[u]=(score,name)
            rows=sorted(ranked.items(),key=lambda x:(-x[1][0],x[0]))[:2]
            roots.append(final);vals.append(rows)
        except (ValueError,OSError,TimeoutError,http.client.HTTPException,zlib.error):continue
    links=[{'url':u,'label':v[1],'snippet':''} for i in range(2) for rows in vals if i<len(rows) for u,v in [rows[i]]]
    return {'links':links[:5]},tuple(roots)

class Discovery:
    def __init__(self,key,plan,active,*,enabled=False,now=lambda:int(time.time()*1000)):
        require(enabled is True and type(key) is bytes and len(key)==32 and callable(active))
        self.key=key;self.plan=plan;self.rec=plan_record(plan);self.sha=digest(self.rec);self.active=active;self.now=now
        self.asked=False;self.finished=False;self.busy=False;self.sources=[];self.attempts=[];self.candidates=[];self.providers=[];self.blocked=set()
    def current(self):
        require(self.active(self.sha) is True and self.rec==plan_record(self.plan))
        research_stop059.check()
    def goal(self,url):
        p=self.plan
        return HostGoal(p.scope,p.question,p.query,p.criteria,(url,),True)
    def evidence(self):
        for r in self.sources:check_capture(self.key,self.goal(r['body']['sources'][0]['url']),r['body']['sources'][0]['url'],r,self.now())
        # evaluate only authenticated rows, never index titles/snippets.
        return evaluate(self.key,self.goal('https://example.org/'),self.sources,self.now())
    def search(self,kind):
        self.current()
        if kind in self.providers:return
        self.providers.append(kind)
        roots=tuple(r for _,r in docs_discovery.selected_roots(self.plan.query))
        try:
            if kind=='official_docs':result,roots=official_candidates(self.plan.question,self.plan.query)
            else:result=web_search.search(self.plan.query)
            self.current()
            seq=choose(result,allowed_roots=roots if kind=='official_docs' else (),seen=[public_web.validate(x) for x in self.candidates])
            self.candidates.extend(seq[:6-len(self.candidates)])
        except (ValueError,OSError,TimeoutError,http.client.HTTPException):
            # Includes provider limits/challenges; never retry the blocked provider.
            self.current()
    def capture(self,url,progress):
        self.current();host=public_web.validate(url)[0]
        if host in self.blocked or any(x['url']==url for x in self.attempts):return
        if len(self.attempts)>=5:return
        observation={'url':url,'state':'interrupted'};self.attempts.append(observation)
        if progress:progress(dict(observation))
        self.current()
        try:
            r=read_one(self.key,self.goal(url),url,self.now)
            self.current();self.sources.append(check_capture(self.key,self.goal(url),url,r,self.now()));observation['state']='body_captured'
        except public_web.RateLimit:
            self.blocked.add(host);observation['state']='rate_limited'
        except public_web.HttpError as error:
            if error.status==429:self.blocked.add(host)
            observation['state']='unavailable'
        except (ValueError,OSError,TimeoutError,http.client.HTTPException):
            self.current();observation['state']='unavailable'
        if progress:progress(dict(observation))
    def complete(self):
        return all(c['state'] in ('observed_context_only','conflicting_declarations') for c in self.evidence())
    def run(self,*,explicit_event=False,progress=None,cancelled=lambda:False):
        require(explicit_event is True and not self.asked and not self.busy)
        self.current();self.asked=True
        return self._run(progress,cancelled)
    def resume(self,*,explicit_event=False,progress=None,cancelled=lambda:False):
        require(explicit_event is True and self.asked and not self.finished and not self.busy)
        self.current()
        return self._run(progress,cancelled)
    def _run(self,progress,cancelled):
        self.busy=True
        # A standalone host must compose its own accepted-turn and cancel
        # checks; this prototype does not replace an application's stream.
        try:
            with research_stop059.observe(lambda _:None,lambda:cancelled() or self.active(self.sha) is not True):
                research_stop059.begin()
                if docs_discovery.selected_roots(self.plan.query):self.search('official_docs')
                for u in self.candidates[:3]:self.capture(u,progress)
                # Missing criterion only: one additional provider search if no
                # complete observation. Keep prior receipts and never repeat GETs.
                if not self.complete():
                    self.search('general')
                    for u in self.candidates:
                        if len(self.attempts)>=5:break
                        self.capture(u,progress)
                        if self.complete():break
                self.current();self.finished=True
                return self.view()
        except research_stop059.Cancelled:
            # Explicit resume may only use not-yet-attempted sources; if the
            # search was interrupted its provider is not replayed.
            require(self.active(self.sha) is True)
            return self.view()
        finally:self.busy=False
    def view(self):
        self.current();values=self.evidence()
        payload={'plan_sha':self.sha,'providers':list(self.providers),'attempts':[dict(x) for x in self.attempts],
          'criteria':values,'source_receipts':list(self.sources),'truth_verified':False,
          'phase':'finished' if self.finished else 'paused','completion':'observed_context_only' if self.complete() else 'missing_criteria'}
        require(len(canonical(payload))<=160000)
        return {'body':payload,'mac':mac(self.key,{'purpose':'public_discovery070','result':payload})}
