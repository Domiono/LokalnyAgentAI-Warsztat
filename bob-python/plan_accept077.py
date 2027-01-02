"""Volatile host review for complete existing informational typed plans.
No free prose inference, model authority, APK build, install or new tool.
"""
import hmac,json,secrets,re
import app_intent069 as doc,native_calc_intent069 as calc,native_timer_intent069 as timer,native_form_intent069 as form,native_compose_intent069 as compose
from goal_contract068 import canonical,digest
from unfulfilled_goal073 import continuation
from goal_flow068 import valid_text
from unmet_choice075 import _peer_clear
from program_handoff071 import owners
HOLD='Ten wybór źródeł nie jest już aktualny. Wróć do dokładnego polecenia.'
BUTTON='Przygotuj źródła'
GUIDE='Niczego nie uruchomiłem. Jeśli nadal chodzi o poprzednią aplikację, możesz potwierdzić przygotowanie jej źródeł ZIP. Nie zbuduję APK ani niczego nie zainstaluję. Jeżeli to inny cel, napisz go wprost.'
INTENTS={doc.PLAN_KIND:doc,calc.PLAN_KIND:calc,timer.PLAN_KIND:timer,form.PLAN_KIND:form,compose.PLAN_KIND:compose}

def row(chat,mid=None):
 q='SELECT m.id,m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id'
 r=chat.db.execute(q+' ORDER BY m.id DESC LIMIT 1' if mid is None else q+' WHERE m.id=?',() if mid is None else (mid,)).fetchone()
 return tuple(r) if r else None
def pair(chat,mid):
 u,a=row(chat,mid-1),row(chat,mid)
 if not u or not a or u[1]!='user' or a[1]!='assistant' or u[3] or a[3] or not valid_text(u[2]) or not a[4]:return None
 try:plan=json.loads(a[4])
 except (ValueError,TypeError):return None
 return u,a,plan

def verified_info(text,anchor,answer,prior=None):
 """Existing parser and exact informational answer, never trust plan shape alone."""
 if type(anchor) is not dict or not valid_text(text):return False
 mod=INTENTS.get(anchor.get('kind'))
 if mod is doc:
  status=doc.classify(text,prior)
  return anchor==doc.PLAN and status in ('docx_info','build_info') and answer in ('Dla prostego czytnika DOCX na Androida: Potrafię przygotować źródła i spróbować lokalnej kompilacji APK. Instalacja to osobne działanie.','Dla prostego czytnika DOCX na Androida: Potrafię przygotować źródła czytnika DOCX. Do APK potrzebny jest lokalny zestaw SDK/JDK lub osobno zatwierdzony warsztat. Instalacja to osobne działanie.')
 if mod not in (calc,timer,form,compose):return False
 try:r=mod.new_goal(text) if prior is None else mod.request(text,prior)
 except (ValueError,TypeError,KeyError):return False
 if mod is compose:
  if r is None or r.kind!='info' or not r.spec or anchor!=mod.plan(r.mode,r.fields,r.implicit,r.result,r.formula,r.info):return False
  expected=mod.INFO+' Pola: '+form.display(r.spec['fields'])+'. Wynik: '+r.spec['result']+' = '+r.spec['calc']['formula']+'. Napisz „Przygotuj źródła” lub „Przygotuj APK”.'
 else:
  if r is None or r[0]!='info' or r[2] is None or anchor!=mod.plan(r[1],r[2]):return False
  val=r[2]
  expected=(calc.INFO+' Wzór: '+val if mod is calc else timer.INFO+' Czasy: '+timer.display(val) if mod is timer else form.READY_INFO+' Pola: '+form.display(val))+'. Napisz „Przygotuj źródła” lub „Przygotuj APK”.'
 return answer==expected

def retire(chat):chat._plan_accept077=None;chat._plan_token077=None

def peer_clear(chat):
 # Existing peer owner gate plus 0.76 current in-process revisions. No owner
 # is activated or cancelled to display an informational card.
 if not _peer_clear(chat):return False
 import saved_spatial_gui076 as saved
 q=saved.get(chat.s)
 if q is not None and (q.pending is not None or q.preview is not None or getattr(q,'erase_choice',None) is not None):return False
 if getattr(getattr(chat.s,'_docx076_review',None),'active',None) is not None or getattr(getattr(chat.s,'_pending_revision076',None),'active',None) is not None:return False
 return True

def bound(chat,record,*,check_latest=True):
 if not record or record['project']!=chat.project_key() or record['owners']!=owners(chat) or not peer_clear(chat):return False
 origin=pair(chat,record['origin'][1][0]);last=pair(chat,record['last'][1][0]);
 return origin==record['origin'] and last==record['last'] and record['plan']==last[2] and (not check_latest or row(chat)==last[1] and record['owner_epoch']==chat.pilot_owner_epoch070)

def current(chat):
 rec=getattr(chat,'_plan_accept077',None)
 try:
  if bound(chat,rec):return rec
 except (ValueError,TypeError,KeyError,AttributeError,OSError):pass
 retire(chat);return None

def install(chat,p,origin):
 rec={'project':chat.project_key(),'owners':owners(chat),'owner_epoch':chat.pilot_owner_epoch070,'origin':origin,'last':p,'plan':p[2]}
 chat._plan_accept077=rec;chat._plan_token077=None

def capture(chat,mid,anchor,answer):
 old=getattr(chat,'_plan_accept077',None);retire(chat)
 if type(anchor) is not dict or anchor.get('kind') not in INTENTS:return
 try:
  p=pair(chat,mid)
  if p is None or p[2]!=anchor or not peer_clear(chat):return
  if verified_info(p[0][2],anchor,answer):install(chat,p,p);return
  # Existing exact typed info continuation (e.g. APK capability question)
  # only from own still-adjacent previously proven plan.
  if old and old['last'][1][0]+2==mid and bound(chat,old,check_latest=False) and anchor==old['plan'] and verified_info(p[0][2],anchor,answer,old['plan']):install(chat,p,old['origin'])
 except (ValueError,TypeError,KeyError,AttributeError,OSError):retire(chat)

def view(chat):
 rec=current(chat)
 if rec is None:return None
 key=digest([rec,chat.browser_epoch068]);token=getattr(chat,'_plan_token077',None)
 if token is None or token[0]!=key:token=(key,secrets.token_urlsafe(24));chat._plan_token077=token
 return {'goal':rec['origin'][0][2],'token':token[1],'epoch':chat.browser_epoch068,'label':BUTTON,'source_only':True}

def clarify(chat,text):
 # Reuse existing generic bare continuation matcher. Never apply to an
 # otherwise explicit new goal or broad pronoun-bearing arbitrary sentence.
 if not continuation(text) or not valid_text(text):return None
 rec=current(chat)
 if rec is None:return None
 chat.add('user',text)
 out=chat.result(GUIDE,anchor=rec['plan'])
 p=pair(chat,row(chat)[0])
 if p is not None and p[0][2]==text and p[2]==rec['plan'] and p[1][2]==GUIDE and peer_clear(chat):
  install(chat,p,rec['origin']);out={**out,'history':chat.history()}
 return out

def choose(chat,data):
 if type(data) is not dict or set(data)!={'token','choice','confirmation','draft','turn_epoch068'} or data['choice'] not in ('source','dismiss') or data['confirmation'] is not True or data['draft']!='' or type(data['token']) is not str or re.fullmatch(r'[A-Za-z0-9_-]{32}',data['token']) is None or type(data['turn_epoch068']) is not int:raise ValueError(HOLD)
 rec=current(chat);cached=getattr(chat,'_plan_token077',None)
 if rec is None or cached is None or data['turn_epoch068']!=chat.browser_epoch068 or cached[0]!=digest([rec,chat.browser_epoch068]) or not hmac.compare_digest(data['token'],cached[1]):raise ValueError(HOLD)
 # Consume before invoking the existing independently scoped source provider.
 # No arbitrary dispatch: exact validated all-family plan, source-only action.
 module=INTENTS[rec['plan']['kind']];retire(chat)
 if data['choice']=='dismiss':
  chat.browser_epoch068+=1
  return {'history':chat.history(),'plan_accept077_dismissed':True,'chat_epoch068':chat.browser_epoch068}
 if module is doc:allowed=doc.classify(BUTTON,rec['plan'])=='create'
 else:
  action=module.request(BUTTON,rec['plan']);allowed=(action is not None and (action.kind=='create' if module is compose else action[0]=='create'))
 if not allowed:raise ValueError(HOLD)
 from turn_ceiling071 import scope,Mode
 with scope(Mode.LOCAL_ONLY):out=module.route(chat,BUTTON,rec['plan'])
 if not isinstance(out,dict):raise ValueError(HOLD)
 return {**out,'network_ceiling071':'local_only'}

def before_event(chat,name):
 if name in ('chat_send','chat_history','info','chat_starters','chat_media','chat_poll','chat_plan_accept077','files') or name.endswith(('_status','_progress','_list','_suggest')):return
 retire(chat)
