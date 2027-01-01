"""Opt-in, process-local visible review. No model authority or replay."""
import copy,secrets,time,hmac
from browser_session066 import Browser066
from visible_browser_review070 import VisibleReview
from public_evidence070 import Capture,digest,require
from public_pilot_gui070 import safe_text
from coordinator070 import Criterion
import linked_section070 as linked
import public_web,turn_ceiling071 as ceiling,typed_research071 as typed,research,current_research066,research_stop059

class ReviewSession(VisibleReview):
 def __init__(self,state,prior):
  self.state=state;self.epoch=state.chat.pilot_owner_epoch070;self.project=state.chat.project_key()
  self.raw=None;self.raw_id=None;self.raw_at=0;self.held_offer=None;self.held_follow=None;self.held_typed=None;self.result=None
  super().__init__(secrets.token_bytes(32),lambda scope:state.browser066 is self and self.scope==scope and self.state.chat.pilot_owner_epoch070==self.epoch and self.state.chat.project_key()==self.project,enabled=True)
  self.current=prior.current;self.back=prior.back;self.forward=prior.forward;self.sequence=prior.sequence
 def change(self):
  super().change();self.held_offer=None;self.held_follow=None;self.held_typed=None
 def open(self,address):
  # The same observer captures raw bytes used by the actually displayed page.
  # Never refetch or capture from result snippets, external visual tab or saved text.
  return super().open(address)
 def observed_raw(self,observation):
  self.raw=observation;self.raw_id=self.current['id'];self.raw_at=self.now()
 def source(self):
  self.current_scope();require(self.raw is not None and self.current and self.raw_id==self.current['id'] and self.now()-self.raw_at<linked.TTL_MS)
  r=self._checked(self.current);require(r['body']['sources'][0]['raw_sha']==__import__('hashlib').sha256(self.raw.raw).hexdigest());return self.raw
 def clear_raw(self):self.raw=None;self.raw_id=None;self.raw_at=0
 def action(self,chat,data):
  before=self.current['id'] if self.current else None
  result=super().action(chat,data)
  if data.get('op') in ('back','forward','search','source','share') and (self.current['id'] if self.current else None)!=before:self.clear_raw()
  return result
 def revision_pin071(self):
  # The action exists only for a newer exact saved URL read under this owner.
  import browser_revision071 as revision
  if self.current and 'capture070' in self.current:
   for p in self.pins:
    if p['url']!=self.current['address'] or p['entry_id']>=self.current['id']:continue
    try:revision.checked_pair(self,p['receipt_id'],self.current['id']);return p['receipt_id']
    except (ValueError,TypeError,KeyError,research_stop059.Cancelled):return None
  return None
 def summary(self):
  self.current_scope();return {'enabled':True,'session':self.scope,'pins':self.pinned(),'can_pin':self.can_pin072(),'pin_status072':self.pin_status072(),'can_link':bool(self.raw is not None and self.current and self.raw_id==self.current['id']),'revision_pin071':self.revision_pin071(),'result':copy.deepcopy(self.result)}
 def offer_links(self,entry_id,root):
  self.current_scope();require(type(entry_id)is int and self.current and self.current['id']==entry_id)
  source=self.source();root=safe_text(root,550);scope=linked.Scope(self.scope,entry_id,root,source.requested_url,True);sha=digest(linked.scope_record(scope));rev=self.rev
  active=lambda x:x==sha and self.state.browser066 is self and self.active(self.scope) and self.rev==rev and self.raw is source and self.current and self.current['id']==entry_id
  receipt=linked.offer(self.key,scope,source,self.now(),active,enabled=True,explicit_event=True)
  token=secrets.token_urlsafe(24);self.pending=None;self.held_typed=None;self.held_offer=(token,scope,source,receipt,active);self.held_follow=None
  return {'offer_token':token,'links':copy.deepcopy(receipt['body']['links']),'network_attempted':False}
 def prepare_follow(self,d):
  require(set(d)=={'offer_token','index','symbol','phrase'} and self.held_offer is not None)
  token,scope,source,receipt,active=self.held_offer
  require(type(d['offer_token'])is str and hmac.compare_digest(token,d['offer_token']))
  symbol=safe_text(d['symbol'],100);phrase=safe_text(d['phrase'],260);require(bool(phrase))
  f=linked.Follow(self.key,scope,source,receipt,d['index'],'Jak działa '+symbol+'? Sprawdź: '+phrase,symbol,(Criterion('symbol','literal',(symbol,)),Criterion('fragment','literal',(phrase,))),active,enabled=True,now=self.now)
  preview=f.preview();token=secrets.token_urlsafe(24);self.held_follow=(token,f,preview['plan_sha']);return {'token':token,'display_question':f.goal.question,**preview}
 def run_follow(self,d):
  require(set(d)=={'token','plan_sha','confirmation'} and d['confirmation'] is True and self.held_follow is not None)
  token,f,sha=self.held_follow;require(type(d['token'])is str and hmac.compare_digest(token,d['token']) and d['plan_sha']==sha)
  if f.preview()["network_required"]:ceiling.require(ceiling.Effect.PUBLIC_READ)
  result=f.run(sha,explicit_event=True,reader=public_web.read_url);self.held_follow=None;self.held_offer=None;self.result=result['body'];return self.summary()

 def prepare_typed(self,d):
  self.current_scope();ceiling.require(ceiling.Effect.PUBLIC_READ)
  require(set(d)=={'question','fields'} and type(d['fields'])is list and 1<=len(d['fields'])<=3)
  question=safe_text(d['question'],350);query=current_research066.request(question);route='current' if query else 'natural'
  if query is None:query=research.query(question)
  if query is None:query=research.explicit_read_query(question);route='explicit'
  fields=[]
  for i,obj in enumerate(d['fields'],1):
   require(type(obj)is dict and set(obj)=={'label','unit'});label=safe_text(obj['label'],157);unit=safe_text(obj['unit'],12)
   require(bool(label) and not label.endswith(':'));fields.append(typed.Criterion('pole'+str(i),'number' if unit else 'value',label+': ','.',unit))
  goal=typed.Goal(self.scope,question,query,route,tuple(fields),True);rev=self.rev
  holder=[]
  review=typed.Review(self.key,goal,lambda sha:self.active(self.scope) and self.rev==rev and self.state.browser066 is self and (not holder or self.held_typed is holder[0]),enabled=True,now=self.now)
  preview=review.preview();self.pending=None;self.held_offer=None;self.held_follow=None;self.held_typed=review;holder.append(review);return preview
 def run_typed(self,d):
  self.current_scope();ceiling.require(ceiling.Effect.PUBLIC_READ)
  require(set(d)=={'token','plan_sha','confirmation'} and d['confirmation'] is True and self.held_typed is not None)
  r=self.held_typed;result=r.run(d['token'],d['plan_sha'],explicit_event=True);require(typed.verify(self.key,r.goal,result,self.now()));self.change();self.result=result['body'];return self.summary()

def close(state):
 old=state.browser066
 if not isinstance(old,ReviewSession):return
 fresh=Browser066();fresh.sequence=old.sequence
 def item(e):return {k:copy.deepcopy(v) for k,v in e.items() if k!='capture070'} if e else None
 fresh.current=item(old.current);fresh.back.extend(item(e) for e in old.back);fresh.forward.extend(item(e) for e in old.forward);state.browser066=fresh
 old.clear_raw();old.pins.clear();old.result=None;old.change()

def valid(state):
 r=state.browser066
 if isinstance(r,ReviewSession):
  try:r.current_scope()
  except ValueError:close(state)
 return state.browser066

def criteria(d):
 phrase=safe_text(d['phrase'],260);before=safe_text(d['before'],160);unit=safe_text(d['unit'],10);after=safe_text(d['after'],160)
 cs=[]
 if phrase:cs.append(Criterion('fragment','literal',(phrase,)))
 if before or unit or after:
  require(unit in ('KiB','MiB','GiB','KB','MB','GB','TB','MHz','GHz','Hz','fps','FPS','ms','s','kg','km','zł','PLN','%') and (before or after));cs.append(Criterion('wartosc','measure',((before+' ') if before else '',unit,(' '+after) if after else '')))
 require(cs);return tuple(cs)

def action(state,data):
 require(type(data)is dict);mode=ceiling.parse(data['network_ceiling071']) if 'network_ceiling071' in data else ceiling.Mode.LEGACY
 with ceiling.scope(mode):return action_scoped(state,{k:v for k,v in data.items() if k!='network_ceiling071'})

def action_scoped(state,data):
 b=valid(state);op=data.get('op')
 if op=='review_status':return b.summary() if isinstance(b,ReviewSession) else {'enabled':False,'pins':[],'result':None}
 if op=='review_enable':
  require(set(data)=={'op','confirmation'} and data['confirmation'] is True and not isinstance(b,ReviewSession));state.browser066=ReviewSession(state,b);return state.browser066.summary()
 if op in ('open','search','link'):ceiling.require(ceiling.Effect.PUBLIC_READ)
 if not isinstance(op,str) or not op.startswith('review_'):return b.action(state.chat,data)
 require(isinstance(b,ReviewSession) and type(data.get('session')) is str and hmac.compare_digest(b.scope,data['session']))
 if op=='review_disable':
  require(set(data)=={'op','session','confirmation'} and data['confirmation'] is True);close(state);return {'enabled':False,'pins':[],'result':None}
 d={k:v for k,v in data.items() if k not in ('op','session')}
 if op=='review_scope_changed072':
  require(set(d)=={'confirmation'} and d['confirmation'] is True);b.change();return b.summary()
 if op=='review_pin':
  require(set(d)=={'id'});p=b.offer_pin(d['id'],explicit_event=True);b.held_offer=None;b.held_follow=None;b.held_typed=None;return p
 if op=='review_remove_pin072':
  require(set(d)=={'receipt_id','confirmation'} and d['confirmation'] is True);b.remove_pin072(d['receipt_id'],explicit_event=True);return b.summary()
 if op=='review_pin_approve':require(set(d)=={'token','display_sha','confirmation'} and d['confirmation'] is True);b.approve_pin(d['token'],d['display_sha'],explicit_event=True);return b.summary()
 if op=='review_compare':
  require(set(d)=={'ids','question','phrase','before','unit','after'} and type(d['ids']) is list);q=safe_text(d['question'],200);p=b.offer_compare(tuple(d['ids']),q,criteria(d),explicit_event=True);b.held_offer=None;b.held_follow=None;b.held_typed=None;return {**p,'display_question':q}
 if op=='review_compare_run':
  require(set(d)=={'token','plan_sha','confirmation'} and d['confirmation'] is True);b.result=b.execute_compare(d['token'],d['plan_sha'],explicit_event=True)['body'];return b.summary()
 if op=='review_revision_prepare':
  import browser_revision071 as revision
  require(set(d)=={'id','pin_id','question','phrase','before','unit','after'} and d['pin_id']==b.revision_pin071() and d['pin_id'] is not None)
  q=safe_text(d['question'],200);cs=criteria(d);p=revision.offer(b,d['pin_id'],d['id'],q,cs,explicit_event=True,enabled=True)
  return {**p,'display_question':q}
 if op=='review_revision_run':
  import browser_revision071 as revision
  require(set(d)=={'token','plan_sha','confirmation'} and d['confirmation'] is True)
  b.result=revision.execute(b,d['token'],d['plan_sha'],explicit_event=True,enabled=True)['body'];return b.summary()
 if op=='review_links':require(set(d)=={'id','root'});return b.offer_links(d['id'],d['root'])
 if op=='review_follow_prepare':return b.prepare_follow(d)
 if op=='review_follow_run':return b.run_follow(d)
 if op=='review_typed_prepare':return b.prepare_typed(d)
 if op=='review_typed_run':return b.run_typed(d)
 raise ValueError('Niepotwierdzona operacja przeglądarki.')
