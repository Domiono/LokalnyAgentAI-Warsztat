"""Research host proposal: edit a verified active advisory draft, never execute.
No model, parser of Polish, HTTP route, persistence of grants or key provisioning.
Call only in serialized trusted host action boundary. Old plan remains until
a second explicit host event selects the exact displayed diff.
"""
import copy,hmac,secrets,time
import goal_contract068 as c
import program_advice070 as advice
import program_pilot070 as pp
import program_backend071 as backend
import program_pilot_gui070 as pg
import turn_frame_gui070 as frames
import turn_ceiling071 as ceiling
from personal_memory import sensitive
from project_read import scrub
class Hold(ValueError): pass
def need(v):
 if not v:raise Hold('Nie potwierdziłem aktualnej poprawki. Plan bez zmian.')
# Explicit scalar data fields, not platform/network, identity, references,
# effect, source, format, arbitrary code or topology. Existing compiler is
# still mandatory, not a local replacement for provider semantics.
EDITABLE={'title','label','min','max','integer','literal','match','case_sensitive','limit','direction','relation','yes','no'}
def slots(goal):
 if type(goal)is dict and goal.get('platform')=='android_records_report':
  backend.compile_goal(goal)
  out={}
  for _,(path,v) in slots(goal['collection']).items():
   path=('collection',)+path;out[c.digest(list(path))[:24]]=(path,v)
  path=('report','title');out[c.digest(list(path))[:24]]=(path,goal['report']['title'])
  need(0<len(out)<=128);return out
 out={}
 def walk(x,p=()):
  if type(x)is dict:
   for k,v in x.items():
    if type(v) in (str,int,bool) and k in EDITABLE:
     if (not p and k=='title') or (len(p)==2 and p[0] in ('nodes','fields','parameters','outputs','computed') and type(p[1])is int):
      path=p+(k,);out[c.digest(list(path))[:24]]=(path,v)
    elif type(v) in (dict,list):walk(v,p+(k,))
  elif type(x)is list:
   for i,v in enumerate(x):walk(v,p+(i,))
 walk(goal);need(0<len(out)<=128)
 return out
def caption(goal,path):
 # Pure UI metadata from exact own typed graph; never authority or parsing.
 if path==("report","title"):return "Raport PDF"
 if path[0]=="collection":return caption(goal["collection"],path[1:])
 if len(path)==1:return "Program"
 kind,i,key=path
 node=goal[kind][i]
 if kind=="nodes":
  names={"number":"Pole liczbowe","file":"Dokument","lines":"Podział tekstu","filter_lines":"Filtr tekstu","where":"Filtr","sort":"Sortowanie","take":"Limit pozycji","compare":"Porównanie","select":"Wynik warunkowy","formula":"Obliczenie"}
  return f"{names.get(node.get('op'),'Krok')} {i+1}"+(" · "+node["label"] if isinstance(node.get("label"),str) else "")
 return {"fields":"Pole","parameters":"Parametr","outputs":"Wynik","computed":"Pole wyliczane"}.get(kind,"Element")+" "+str(i+1)+(" · "+node["label"] if isinstance(node.get("label"),str) else "")
def replace(g,path,new):
 o=g
 for k in path[:-1]:o=o[k]
 o[path[-1]]=new
def peer_candidates(s):
 ch=s.chat
 p=getattr(ch,'_program_pilot070',None);geo=getattr(s,'_geometry070_review',None)
 out=[]
 if p is not None and p.pending is not None:
  row,g,t,raw=p.pending
  try:
   need(raw is None and p.enabled and pg.flag(s)=='enabled')
   p.current(row,t,'advisory');need(c.digest(g)==row['graph_sha'])
   backend.compile_goal(g)
   out.append('program')
  except (ValueError,TypeError,KeyError):out.append('unsupported_or_stale')
 if geo is not None and frames.geometry_review_pending(ch):out.append('geometry')
 # Stage1 retained-spatial Store has a separate volatile draft/preview.
 # No protected storage access, no implicit retirement, even if stale.
 saved=getattr(s,'_saved_spatial076',None)
 if saved is not None and (saved.pending is not None or saved.preview is not None):out.append('saved_geometry')
 # Manager erase challenge is a distinct volatile owner; never inspect its snapshot/records.
 if saved is not None and getattr(saved,'erase_choice',None) is not None:out.append('saved_geometry_erase')
 pub=getattr(ch,'_public_ui070',None);reader=getattr(ch,'_read_pilot070',None)
 if getattr(pub,'review',None) is not None or getattr(reader,'pending',None) is not None:out.append('other_review')
 if ch.db.execute("SELECT 1 FROM chat_options WHERE name IN ('public_capture_scope070_HOLD','local_goal_pilot_active070_HOLD','conversation_frame070_HOLD') LIMIT 1").fetchone():out.append('other_retained')
 if ch.flow is not None or ch.s.w.pending or ch.s.w.groups or ch.db.execute('SELECT 1 FROM chat_runs LIMIT 1').fetchone():out.append('other_work')
 return out
class Session:
 def __init__(self,state,clock=time.monotonic):
  self.state=state;self.clock=clock;self.active=None;self.lineage=None
 def snapshot(self):
  p=getattr(self.state.chat,'_program_pilot070',None)
  need(peer_candidates(self.state)==['program'] and p is not None)
  return p,pg._scope(self.state,p),frames.owners(self.state.chat)
 def begin(self,text,mode,*,explicit_event=False):
  # Calling this from model context never grants an event. User action chooses
  # "revise pending goal"; ordinary chat is not intercepted by this prototype.
  need(explicit_event is True and type(mode)is ceiling.Mode and type(text)is str and text==text.strip() and 1<=len(text)<=1000 and not sensitive(text) and scrub(text)==text and not any(ord(ch)<32 for ch in text))
  self.active=None;choices=peer_candidates(self.state)
  if choices!=['program']:
   return {'status':'clarify','candidates':choices,'message':'Wybierz dokładny bieżący plan. Nie zmieniono żadnego zadania.'}
  p,scope,owner=self.snapshot();row,g,_,_=p.pending
  old=pp.latest(self.state.chat)[2];root=old;turns=[]
  if self.lineage is not None and self.lineage[0] is p and self.lineage[1]==p.pending[2] and self.lineage[2]==c.digest(g):
   root=self.lineage[3];turns=list(self.lineage[4])
  need(len(turns)<8)
  token=secrets.token_urlsafe(24);cap={'token':token,'scope':scope,'owner':owner,'text':text,'mode':mode,'p':p,'graph':copy.deepcopy(g),'old':old,'root':root,'turns':turns,'until':self.clock()+30}
  self.active=cap
  return {'status':'choose_fields','token':token,'original_goal':cap['root'],'prior_corrections':list(cap['turns']),'followup':text,'mode':mode.value,'current_preview':advice.preview(g),'fields':[{'id':i,'path':list(path),'caption':caption(g,path),'current':v} for i,(path,v) in slots(g).items()], 'executed':False}
 def checked(self,token):
  a=self.active;need(a is not None and type(token)is str and hmac.compare_digest(token,a['token']) and self.clock()<=a['until'])
  p,scope,owner=self.snapshot();need(p is a['p'] and scope==a['scope'] and owner==a['owner'] and c.digest(p.pending[1])==c.digest(a['graph']))
  return a
 def propose(self,token,edits):
  # Candidate information may be untrusted; nothing is changed; present exact
  # before/after values and full provider preview for independent human review.
  a=self.checked(token)
  for k in ('candidate','diff','seal'):a.pop(k,None)
  if not edits:return {'status':'clarify','message':'Które pole i jaka nowa wartość? Plan bez zmian.'}
  need(type(edits)is list and 1<=len(edits)<=6)
  table=slots(a['graph']);g=copy.deepcopy(a['graph']);seen=set();diff=[]
  for e in edits:
   need(type(e)is dict and set(e)=={'field','old','new'} and type(e['field'])is str and e['field'] in table and e['field'] not in seen)
   path,old=table[e['field']];new=e['new'];need(type(e['old']) is type(old) and e['old']==old and type(new)is type(old) and new!=old)
   if type(new)is str:need(1<=len(new)<=128 and not sensitive(new) and scrub(new)==new and not any(ord(ch)<32 for ch in new))
   seen.add(e['field']);replace(g,path,new);diff.append({'path':list(path),'old':old,'new':new})
  need(g['platform']==a['graph']['platform'])
  if g['platform']=='android_records_report':need(g['collection']['network']==a['graph']['collection']['network']=='none' and g['report']['version']==a['graph']['report']['version'] and g['report']['table_ref']==a['graph']['report']['table_ref'] and g['report']['summary_refs']==a['graph']['report']['summary_refs'])
  else:need(g['network']==a['graph']['network']=='none')
  backend.compile_goal(g);preview=advice.preview(g)
  seal=c.digest([a['text'],a['old'],a['root'],a['turns'],a['mode'].value,c.digest(a['graph']),diff,c.digest(g),preview])
  a.update(candidate=g,diff=diff,seal=seal)
  return {'status':'review','advisory_only':True,'token':token,'review_sha':seal,'original_goal':a['root'],'prior_corrections':list(a['turns']),'followup':a['text'],'diff':copy.deepcopy(diff),'preview':preview,'executed':False}
 def commit(self,token,review_sha,mode,*,explicit_confirmation=False):
  need(explicit_confirmation is True and type(mode)is ceiling.Mode)
  a=self.checked(token);need(a.get('seal')==review_sha and mode is a['mode'] and type(review_sha)is str)
  # Existing declaration-only ProgramPilot transition. This creates a fresh
  # reviewed graph, not an archive, executable, APK or file. No peer can be
  # retired: snapshot requires exactly one valid owner; actual host lock needed.
  with ceiling.scope(mode):
   self.checked(token)
   p=a['p'];goal=copy.deepcopy(a['candidate']);backend.compile_goal(goal)
   closure=pg._closure(self.state,p);need(closure=='Plan programu został odrzucony. Nie zapisano źródeł i niczego nie uruchomiono.')
   out=p.prepare(a['text'],goal,explicit_event=True,close_previous=closure)
   need(out['status']=='advisory_only' and p.pending[3] is None)
  self.lineage=(p,out['token'],c.digest(goal),a['root'],a['turns']+[a['text']])
  self.active=None
  return {'status':'advisory_only','graph_sha':out['graph_sha'],'fresh_review_token':out['token'],'previous_goal':a['old'],'followup':a['text'],'preview':advice.preview(goal),'source_created':False,'executed':False,'mode':mode.value}
