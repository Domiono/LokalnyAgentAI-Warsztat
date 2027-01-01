"""Isolated typed same-URL historical observation comparison. No network authority.
Reuses current ReviewSession owner, existing same-event signed pin and current
capture, exact criteria and span verification. No whole-page/change/independence claim.
"""
import copy,hmac,secrets
from browser_review_gui071 import ReviewSession
from coordinator070 import HostGoal,goal_record,matches
from public_evidence070 import ReuseAuthority,require,digest,mac,canonical,span,reuse,TTL_MS
from public_pilot_gui070 import safe_text
import research_stop059
KIND='browser_same_url_revision071_HOLD'; PURPOSE='browser_same_url_revision071'

def source_meta(receipt):
 b=receipt['body'];s=b['sources'][0]
 return {'url':s['url'],'receipt_id':digest(receipt),'captured_ms':b['captured_ms'],'raw_sha':s['raw_sha'],'row_count':len(s['rows']),'bounded_capture':True}

def checked_pair(review,old_id,current_id):
 require(type(review)is ReviewSession and type(old_id)is str and type(current_id)is int);review.current_scope();research_stop059.check()
 pin=next((x for x in review.pins if x['receipt_id']==old_id),None);e=review.current
 require(pin is not None and type(e)is dict and e['id']==current_id and current_id>pin['entry_id'])
 old=review._checked_pin(pin);new=review._checked(e);a=source_meta(old);b=source_meta(new)
 require(a['url']==b['url']==pin['url']==e['address'] and a['receipt_id']!=b['receipt_id'] and a['captured_ms']<b['captured_ms']<=review.now())
 return old,new

def goal(review,question,criteria,url):
 require(bool(safe_text(question,200)))
 g=HostGoal(review.scope,question,PURPOSE,criteria,(url,),True);record=goal_record(g)
 for c in criteria:
  fields=tuple(safe_text(x,300) for x in c.text)
  require(bool(fields[0]) if c.kind=='literal' else bool(fields[1]) and bool(fields[0] or fields[2]))
 return g,record

def extract(key,g,r,c,now):
 source=r['body']['sources'][0];authority=ReuseAuthority(g.scope,source['url'],g.question,digest(r),False,True);items=[]
 for i,row in enumerate(source['rows']):
  research_stop059.check();m=matches(row,c)
  if m is None:continue
  # A repeated phrase in one row is not a uniquely identified passage.
  multiple=c.kind=='literal' and row.count(c.text[0])>1
  ref=span(r,0,i,m[0],m[1]);obs=reuse(key,authority,r,[ref],now)['items'][0]
  items.append(({**obs,'receipt_id':digest(r),'captured_ms':r['body']['captured_ms']},m[2],multiple))
 return items

def compare(key,g,old,new,now):
 results=[]
 for c in g.criteria:
  a=extract(key,g,old,c,now);b=extract(key,g,new,c,now)
  if len(a)>1 or len(b)>1 or any(x[2] for x in a+b):state='ambiguous_observation'
  elif not a and not b:state='neither_observed'
  elif not a:state='before_not_observed'
  elif not b:state='after_not_observed'
  elif c.kind=='literal':state='literal_in_both'
  else:state='observed_measure_same' if a[0][1]==b[0][1] else 'observed_measure_changed'
  results.append({'id':c.id,'state':state,'before':[x[0] for x in a[:3]],'after':[x[0] for x in b[:3]],'before_count':len(a),'after_count':len(b)})
 return results

def plan_record(review,pin_id,entry_id,g,receipt_pair):
 a,b=receipt_pair
 return {'scope':review.scope,'revision':review.rev,'old_pin_id':pin_id,'current_entry_id':entry_id,'goal':goal_record(g),'before':source_meta(a),'after':source_meta(b),'network_required':False}

def offer(review,pin_id,entry_id,question,criteria,*,explicit_event=False,enabled=False):
 require(enabled is True and explicit_event is True)
 pair=checked_pair(review,pin_id,entry_id);g,_=goal(review,question,criteria,source_meta(pair[1])['url'])
 # Only a successfully validated new offer invalidates previous owner drafts.
 review.change();record=plan_record(review,pin_id,entry_id,g,pair);token=secrets.token_hex(32);sha=digest(record)
 review.pending={'kind':'revision071','token':token,'plan_sha':sha,'record':copy.deepcopy(record),'goal':g,'revision':review.rev}
 return {'token':token,'plan':record,'plan_sha':sha,'network_attempted':False}

def execute(review,token,plan_sha,*,explicit_event=False,enabled=False):
 require(enabled is True and explicit_event is True and type(review)is ReviewSession);review.current_scope();p=review.pending
 require(type(p)is dict and p.get('kind')=='revision071' and type(token)is str and hmac.compare_digest(token,p['token']) and plan_sha==p['plan_sha'] and p['revision']==review.rev)
 record=p['record'];g=p['goal'];pair=checked_pair(review,record['old_pin_id'],record['current_entry_id']);require(digest(record)==plan_sha and plan_record(review,record['old_pin_id'],record['current_entry_id'],g,pair)==record)
 before,after=map(source_meta,pair);values=compare(review.key,g,*pair,review.now());review.current_scope();require(review.pending is p)
 out={'kind':KIND,'plan_sha':plan_sha,'before':before,'after':after,'same_body_bytes':before['raw_sha']==after['raw_sha'],'criteria':values,'network_attempted':False,'truth_verified':False,'complete_page_verified':False,'independent_sources_confirmed':False,'observation_scope':'two_bounded_captures_same_exact_url'}
 require(len(canonical(out))<=60000);review.change()
 return {'body':out,'mac':mac(review.key,{'purpose':PURPOSE,'result':out})}

def verify(review,plan,question,criteria,receipt):
 """Independent local verification against the actual selected signed snapshots."""
 require(type(receipt)is dict and set(receipt)=={'body','mac'} and type(plan)is dict and set(plan)=={'scope','revision','old_pin_id','current_entry_id','goal','before','after','network_required'})
 pair=checked_pair(review,plan['old_pin_id'],plan['current_entry_id']);g,rec=goal(review,question,criteria,source_meta(pair[1])['url']);before,after=map(source_meta,pair)
 require(plan['scope']==review.scope and plan['goal']==rec and plan['before']==before and plan['after']==after and plan['network_required'] is False)
 expected={'kind':KIND,'plan_sha':digest(plan),'before':before,'after':after,'same_body_bytes':before['raw_sha']==after['raw_sha'],'criteria':compare(review.key,g,*pair,review.now()),'network_attempted':False,'truth_verified':False,'complete_page_verified':False,'independent_sources_confirmed':False,'observation_scope':'two_bounded_captures_same_exact_url'}
 require(type(receipt['mac'])is str and hmac.compare_digest(receipt['mac'],mac(review.key,{'purpose':PURPOSE,'result':expected})) and receipt['body']==expected)
 return True
