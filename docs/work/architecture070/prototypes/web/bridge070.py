"""Feature-off 070 prototype for the existing explicit two-source route only."""
from dataclasses import dataclass,field
from threading import Lock
import http.client
import public_web,direct_compare055,research_stop059,goal_public_research068 as old
from personal_memory import sensitive
from project_read import scrub
from natural_chat import fold
from coordinator070 import HostGoal,goal_record,coordinate,verify_saved,render
from public_evidence070 import Capture,body,digest,require

@dataclass
class HostPermit:
    goal_sha:str
    scope:str
    generation:int
    accepted:bool=False
    consumed:bool=False
    lock:object=field(default_factory=Lock,repr=False,compare=False)

def run(question,goal,permit,current_scope,current_generation,key,now_ms,*,enabled=False,progress=None,host_is_current=None):
    if enabled is not True:return None  # unchanged caller legacy route
    require(callable(host_is_current) and host_is_current() is True)
    require(type(goal)is HostGoal and type(permit)is HostPermit and permit.accepted is True and permit.consumed is False)
    g=goal_record(goal)
    require(question==goal.question and goal.scope==current_scope==permit.scope and digest(g)==permit.goal_sha and type(current_generation)is int and permit.generation==current_generation)
    require(not sensitive(question) and scrub(question)==question and old.VETO.search(fold(question)) is None and not old.address_lookup(question,goal.topic) and 1<=len(question)<=350 and not any(ord(x)<32 for x in question))
    route=direct_compare055.requested(question)
    require(route is not None and tuple(route[:2])==goal.urls and route[2]==goal.topic and len(set(goal.urls))==2)
    require(not old.VETO.search(fold(goal.topic)))
    # An untrusted model/author/content cannot obtain or extend this host permit.
    with permit.lock:
        require(permit.consumed is False and host_is_current() is True)
        permit.consumed=True
    research_stop059.begin()
    captures={};attempts=[]
    for url in goal.urls:
        research_stop059.check()
        require(host_is_current() is True)
        if progress:progress("Odczyt wskazanego adresu: "+url)
        require(host_is_current() is True)
        observed=[]
        def record(final_url,raw,content_type,page):
            require(final_url==url and page.get('url')==url and public_web._mime(content_type)=='text/html' and not observed)
            # Strict normalized complete blocks must also exist in the actual
            # original content-type production parser result (charset parity).
            rows=body(raw,url)
            require(bool(rows) and all(x in page.get('actual_body069',[]) for x in rows))
            observed.append(Capture(url,final_url,raw))
        try:
            page=public_web.read_url(url,capture_html=record)
            require(len(observed)==1 and page.get('url')==url)
            captures[url]=observed[0];attempts.append({'url':url,'state':'body_captured'})
        except research_stop059.Cancelled:raise
        except (ValueError,OSError,TimeoutError,http.client.HTTPException,TypeError):
            attempts.append({'url':url,'state':'read_unavailable'})
    research_stop059.check()
    require(host_is_current() is True)
    signed=coordinate(key,goal,captures,now_ms,enabled=True)
    require(verify_saved(key,goal,signed,now_ms))
    # Network/host outcome is visible but never a factual verification. Full
    # authenticated source receipt stays with host, not generic model/legacy
    # research memory. Exact source URLs stay in visible chat text.
    text=render(key,goal,signed,now_ms)
    if any(x['state']!='body_captured' for x in attempts):
        text += '\nNie udało się odczytać wszystkich wskazanych adresów; nie zgaduję brakujących treści.'
    anchor={'kind':'public_capture070_HOLD','status':'inconclusive','truth_verified':False,'question_sha':g['question_sha'],'goal_sha':digest(g),'receipt_id':digest(signed),'attempts':attempts,'criteria':[{'id':c['id'],'state':c['state'],'refs':[{'url':ev['url'],'ref':ev['ref'],'receipt_id':ev['receipt_id']} for ev in c['evidence']]} for c in signed['body']['criteria']]}
    return text,anchor,signed
