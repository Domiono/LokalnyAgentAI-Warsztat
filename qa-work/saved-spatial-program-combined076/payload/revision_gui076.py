"""Isolated optional trusted State actions; no model, dispatch or persistence."""
import copy
import goal_contract068 as c
import revision076 as r
import turn_ceiling071 as ceiling
import program_pilot070 as pp
ACTIONS={'pilot076_revision_'+x for x in ('begin','review','commit','cancel')}
def geometry_owner_accepted(state,name):
 # Only successful exact State lifetime events, not status/read/failed
 # requests. Even same-history start/finish retires just revision challenge.
 # Manager erase offer has its own active owner; no protected snapshot read.
 saved_events={'pilot070_geometry_saved_'+x for x in ('enable','manage_open','disable','erase_offer','erase_confirm','adopt','prepare','run','keep','discard','undo')}
 ordinary_events={'pilot070_geometry_'+x for x in ('enable','disable','prepare','select','discard','export','revise','spatial_prepare')}
 if name in saved_events|ordinary_events:
  session=getattr(state,'_pending_revision076',None)
  if session is not None:session.active=None
def require(v):
 if not v:raise r.Hold('Nie potwierdziłem tej poprawki. Sprawdź bieżący plan.')
def own(state, d):
 require(type(d.get('epoch')) is int and d['epoch']==state.chat.browser_epoch068)
 p=getattr(state.chat,'_program_pilot070',None)
 require(p is not None and type(d.get('program_token')) is str and type(d.get('graph_sha')) is str)
 slot=p.owned(d['program_token'],'advisory');p.current(slot[0],slot[2],'advisory')
 require(slot[0]['graph_sha']==d['graph_sha'] and slot[3] is None)
 return p
def session(state):
 s=getattr(state,'_pending_revision076',None)
 if s is None:s=r.Session(state);state._pending_revision076=s
 return s
def action(state,name,d):
 require(type(d)is dict and name in ACTIONS)
 # Explicit user event through State/localhost authenticated route only.
 common={'epoch','program_token','graph_sha'}
 if name=='pilot076_revision_begin':
  require(set(d)==common|{'correction','mode','confirmation'} and d['confirmation'] is True)
  own(state,d);return session(state).begin(d['correction'],ceiling.parse(d['mode']),explicit_event=True)
 require('revision_token' in d)
 own(state,d);s=session(state);a=s.checked(d['revision_token'])
 if name=='pilot076_revision_cancel':
  require(set(d)==common|{'revision_token','confirmation'} and d['confirmation'] is True)
  s.active=None;return {'status':'cancelled','message':'Poprawkę odrzucono. Wcześniejszy plan pozostał.'}
 if name=='pilot076_revision_review':
  require(set(d)==common|{'revision_token','correction','mode','edits'} and d['correction']==a['text'] and d['mode']==a['mode'].value)
  a.pop('reviewed_edits',None)
  out=s.propose(d['revision_token'],d['edits'])
  if out['status']=='review':a['reviewed_edits']=copy.deepcopy(d['edits'])
  return out
 require(name=='pilot076_revision_commit' and set(d)==common|{'revision_token','correction','mode','review_sha','confirmation','edits'} and d['confirmation'] is True)
 require(d['correction']==a['text'] and d['mode']==a['mode'].value)
 # Re-render exact submitted current values against previously reviewed digest.
 require(a.get('seal')==d['review_sha'])
 require('reviewed_edits' in a and c.canonical(a['reviewed_edits'])==c.canonical(d['edits']))
 out=s.commit(d['revision_token'],d['review_sha'],a['mode'],explicit_confirmation=True)
 return {**out,'token':out['fresh_review_token'],'history':state.chat.history(),'chat_epoch068':state.chat.browser_epoch068}
