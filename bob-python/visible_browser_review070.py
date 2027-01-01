"""HOLD: explicit selection of actually seen public text browser snapshots.
No external/browser-cookie/DOM access, no implicit GET while selecting/comparing,
no product mount. Current source receipt created with same public HTML read.
"""
import copy,hmac,secrets,time,http.client
from browser_session066 import Browser066
import public_web,page_evidence,research_stop059
from public_evidence070 import Capture,CaptureAuthority,ReuseAuthority,capture,reuse,span,digest,mac,canonical,require
from coordinator070 import HostGoal,goal_record,matches

class VisibleReview(Browser066):
    def __init__(self,key,active,*,enabled=False,now=lambda:int(time.time()*1000)):
        require(enabled is True and type(key)is bytes and len(key)==32 and callable(active))
        super().__init__();self.key=key;self.active=active;self.now=now;self.scope=secrets.token_hex(32)
        self.pins=[];self.pending=None;self.rev=0
    def current_scope(self):
        require(self.active(self.scope) is True)
    def change(self):
        self.rev+=1;self.pending=None
    def push(self,e):
        self.current_scope();self.change();return super().push(e)
    def open(self,address):
        self.current_scope();url=self.address(address);observed=[]
        def record(actual,raw,ctype,page):
            self.current_scope();require(actual==url and page.get('url')==url and public_web._mime(ctype)=='text/html' and not observed)
            observed.append(Capture(url,actual,raw))
        # Same actual browser read, no second acquisition for a pin. Pilot
        # exact URL policy holds redirects and unsupported non-HTML.
        page=public_web.read_url(url,capture_html=record);self.current_scope()
        require(page.get('url')==url and len(observed)==1)
        anchor=page_evidence.anchor(page,direct=True);links=[];host=public_web.validate(url)[0].removeprefix('www.')
        for x in anchor['links'][:8]:
            try:
                if public_web.validate(x['url'])[0].removeprefix('www.')==host:links.append({'url':x['url'],'label':public_web.clean(x['label'],160)})
            except (ValueError,TypeError,KeyError):continue
        anchor['links']=links
        r=capture(self.key,CaptureAuthority(self.scope,'browser_public_selection070',url,(url,),True),observed,self.now())
        # Retain exact body observations only in host memory, not browser raw
        # HTML or UI model input. Existing text view still shows ordinary read.
        out=self.push({'address':url,'text':public_web.format_result({**page,'links':links}),'links':links,'visual':url,'anchor':anchor,'capture070':r})
        observer=getattr(self,'observed_raw',None)
        if observer is not None:observer(observed[0])
        return out
    def search(self,scope,q):
        self.current_scope()
        # Prototype owns this explicit browser search only; integrate with the
        # app's existing cancellation stream before mounting.
        with research_stop059.observe(lambda _:None,lambda:self.active(self.scope) is not True):
            research_stop059.begin();return super().search(scope,q)
    def action(self,chat,data):
        self.current_scope()
        before=self.current.get('id') if self.current else None
        out=super().action(chat,data)
        after=self.current.get('id') if self.current else None
        # Back/forward must invalidate stale exact selection previews too.
        if data.get('op') in ('back','forward') and after!=before:self.change()
        return out
    def _checked(self,entry):
        self.current_scope()
        require(type(entry)is dict and type(entry.get('id'))is int and entry.get('anchor',{}).get('kind')=='web')
        r=entry.get('capture070');require(type(r)is dict and set(r)=={'body','mac'})
        b=r['body'];url=entry['address'];require(hmac.compare_digest(r['mac'],mac(self.key,b)) and b['scope']==self.scope and b['topic_sha']==digest(url) and b['capture_question_sha']==digest('browser_public_selection070') and b['captured_ms']<=self.now()<b['expires_ms'])
        src=b['sources'];require(len(src)==1 and src[0]['url']==url and entry['anchor']['url']==url and src[0]['origin_sha']==digest({'url':url,'raw_sha':src[0]['raw_sha']}))
        return r
    def offer_pin(self,entry_id,*,explicit_event=False):
        self.current_scope();require(explicit_event is True and self.current is not None and type(entry_id)is int and self.current['id']==entry_id and len(self.pins)<3)
        r=self._checked(self.current);src=r['body']['sources'][0]
        require(not any(p['url']==src['url'] for p in self.pins))
        pin={'entry_id':entry_id,'url':src['url'],'receipt_id':digest(r),'rows':copy.deepcopy(src['rows']),'captured_ms':r['body']['captured_ms']}
        token=secrets.token_hex(32);self.pending={'kind':'pin','revision':self.rev,'token':token,'display_sha':digest(pin)}
        return {'token':token,'preview':pin,'display_sha':digest(pin),'network_attempted':False}
    def approve_pin(self,token,display_sha,*,explicit_event=False):
        self.current_scope();p=self.pending;require(explicit_event is True and p is not None and p['kind']=='pin' and type(token)is str and hmac.compare_digest(p['token'],token) and p['revision']==self.rev and p['display_sha']==display_sha)
        e=self.current;r=self._checked(e);src=r['body']['sources'][0]
        preview={'entry_id':e['id'],'url':src['url'],'receipt_id':digest(r),'rows':copy.deepcopy(src['rows']),'captured_ms':r['body']['captured_ms']}
        require(digest(preview)==display_sha and len(self.pins)<3 and not any(x['url']==src['url'] for x in self.pins))
        self.pins.append({**preview,'receipt':copy.deepcopy(r)});self.change()
        return self.pinned()
    def pinned(self):
        self.current_scope();return [{k:copy.deepcopy(v) for k,v in p.items() if k!='receipt'} for p in self.pins]
    def offer_compare(self,receipt_ids,question,criteria,*,explicit_event=False):
        self.current_scope();require(explicit_event is True and type(receipt_ids)is tuple and 2<=len(receipt_ids)<=3 and len(set(receipt_ids))==len(receipt_ids))
        chosen=[next((p for p in self.pins if p['receipt_id']==i),None) for i in receipt_ids];require(all(p is not None for p in chosen))
        goal=HostGoal(self.scope,question,'browser_selected_sources070',criteria,tuple(p['url'] for p in chosen),True);record=goal_record(goal)
        # Revalidate existing local receipts, never request network.
        for p in chosen:self._checked_pin(p)
        plan={'goal':record,'receipt_ids':list(receipt_ids),'revision':self.rev}
        token=secrets.token_hex(32);self.pending={'kind':'compare','revision':self.rev,'token':token,'plan_sha':digest(plan),'goal':goal,'ids':receipt_ids}
        return {'token':token,'plan':plan,'plan_sha':digest(plan),'network_attempted':False}
    def can_pin072(self):
        self.current_scope()
        try:
            if len(self.pins)>=3 or not self.current:return False
            r=self._checked(self.current);url=r['body']['sources'][0]['url']
            return not any(p['url']==url for p in self.pins)
        except (ValueError,TypeError,KeyError):return False
    def pin_status072(self):
        self.current_scope();out={}
        for p in self.pins:
            self._checked_pin(p,fresh=False)
            out[p['receipt_id']]=self.now()<p['receipt']['body']['expires_ms']
        return out
    def remove_pin072(self,receipt_id,*,explicit_event=False):
        self.current_scope();require(explicit_event is True and type(receipt_id)is str)
        p=next((x for x in self.pins if hmac.compare_digest(x['receipt_id'],receipt_id)),None);require(p is not None)
        self._checked_pin(p,fresh=False);self.current_scope();self.pins.remove(p);self.change()
        return self.pinned()
    def _checked_pin(self,p,*,fresh=True):
        r=p['receipt'];b=r['body'];src=b['sources'][0]
        require(hmac.compare_digest(r['mac'],mac(self.key,b)) and digest(r)==p['receipt_id'] and b['scope']==self.scope and b['topic_sha']==digest(p['url']) and b['capture_question_sha']==digest('browser_public_selection070') and len(b['sources'])==1 and src['url']==p['url'] and src['rows']==p['rows'] and src['origin_sha']==digest({'url':p['url'],'raw_sha':src['raw_sha']}) and b['captured_ms']==p['captured_ms']<=self.now() and b['expires_ms']-b['captured_ms']==600_000 and (not fresh or self.now()<b['expires_ms']))
        return r
    def execute_compare(self,token,plan_sha,*,explicit_event=False):
        self.current_scope();p=self.pending
        require(explicit_event is True and p is not None and p['kind']=='compare' and type(token)is str and hmac.compare_digest(p['token'],token) and p['revision']==self.rev and p['plan_sha']==plan_sha)
        goal=p['goal'];items=[next((x for x in self.pins if x['receipt_id']==i),None) for i in p['ids']];require(all(x is not None for x in items))
        values=[]
        for c in goal.criteria:
            observations=[];numbers=set()
            for item in items:
                r=self._checked_pin(item);rows=item['rows'];a=ReuseAuthority(self.scope,item['url'],goal.question,item['receipt_id'],False,True)
                for i,row in enumerate(rows):
                    m=matches(row,c)
                    if m is None:continue
                    ref=span(r,0,i,m[0],m[1]);out=reuse(self.key,a,r,[ref],self.now())
                    observations.append({**out['items'][0],'receipt_id':item['receipt_id'],'captured_ms':item['captured_ms']})
                    if m[2] is not None:numbers.add(m[2])
            state='unknown' if not observations else 'unknown_limited' if len(observations)>6 else 'conflicting_declarations' if len(numbers)>1 else 'observed_context_only'
            values.append({'id':c.id,'state':state,'evidence':observations[:6]})
        payload={'kind':'visible_browser_comparison070_HOLD','plan_sha':plan_sha,'sources':[{'url':x['url'],'receipt_id':x['receipt_id'],'captured_ms':x['captured_ms']} for x in items],'criteria':values,'truth_verified':False,'network_attempted':False}
        require(len(canonical(payload))<=160000);self.current_scope();self.change()
        return {'body':payload,'mac':mac(self.key,{'purpose':'visible_browser_comparison070','result':payload})}
