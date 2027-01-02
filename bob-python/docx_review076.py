"""One explicitly selected local DOCX; volatile reviewed evidence only.
No semantic inference, no persistent receipt, no model exposure or dispatch.
The user's question is bound verbatim to evidence, not interpreted as authority.
"""
import copy,hmac,secrets,time,os,stat,unicodedata,hashlib,re
import goal_contract068 as c,turn_frame_gui070 as frames,turn_ceiling071 as ceiling
import local_docx076
from program_adapters import clean_part
from personal_memory import sensitive
ACTIONS={'docx076_'+v for v in ('offer','offer_attachment','read','accept','question','discard','status')}
MSG='Nie potwierdziłem tej sesji lub wybranego DOCX. Wybierz dokument ponownie.'
class Hold(ValueError):pass
def need(v):
    if not v:raise Hold(MSG)
def valid_path(s):
    return type(s)is str and 0<len(s)<=200 and s==s.strip() and s.lower().endswith('.docx') and ':' not in s and '\\' not in s and not sensitive(s) and all(ch.isprintable() and unicodedata.category(ch)!='Cf' for ch in s) and 1<=len(s.split('/'))<=8 and all(clean_part(p) and p.rstrip(' .')==p for p in s.split('/'))
def valid_question(q):
    return type(q)is str and 1<=len(q)<=2000 and bool(q.strip()) and not any(unicodedata.category(ch) in ('Cs','Cc') and ch not in '\n\t' for ch in q)
def current(s):
    ch=s.chat
    p=getattr(ch,'_program_pilot070',None);r=getattr(ch,'_read_pilot070',None);pub=getattr(ch,'_public_ui070',None);saved=getattr(s,'_saved_spatial076',None)
    need(not (getattr(p,'pending',None) or getattr(r,'pending',None) or getattr(pub,'review',None) or frames.geometry_review_pending(ch) or (saved is not None and (saved.pending is not None or saved.preview is not None or getattr(saved,'erase_choice',None) is not None)) or ch.flow is not None or s.w.pending or s.w.groups or ch.db.execute('SELECT 1 FROM chat_runs LIMIT 1').fetchone() or ch.db.execute("SELECT 1 FROM chat_options WHERE name IN ('public_capture_scope070_HOLD','local_goal_pilot_active070_HOLD','conversation_frame070_HOLD') LIMIT 1").fetchone()))
    root=s.w.root;st=root.stat(follow_symlinks=False);need(root.resolve(strict=True)==root and stat.S_ISDIR(st.st_mode))
    if os.name=='nt':need(not (getattr(st,'st_file_attributes',0)&getattr(stat,'FILE_ATTRIBUTE_REPARSE_POINT',0x400)))
    rid=(st.st_dev,st.st_ino)
    last=ch.db.execute('SELECT id,role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 1').fetchone()
    scope=c.digest([ch.project_key(),ch.browser_epoch068,ch.pilot_owner_epoch070,frames.owners(ch),last,rid])
    return scope,rid
class Session:
    def __init__(self,state,clock=time.monotonic):
        self.state=state;self.clock=clock;self.active=None
    def _checked(self,token,phase=None):
        a=self.active
        need(a is not None and type(token)is str and hmac.compare_digest(token,a['token']))
        need(self.clock()<=a['until'] and (phase is None or a['phase']==phase))
        if current(self.state)!=a['scope']:
            self.active=None;raise Hold(MSG)
        return a
    def _rotate(self,a,phase):
        a['token']=secrets.token_urlsafe(24);a['phase']=phase;a['until']=self.clock()+(300 if phase=='accepted' else 60)
        return a['token']
    def _snapshot(self,a):
        # The user selected this one path; no directory enumeration or fallback.
        need(current(self.state)==a['scope'])
        with ceiling.scope(ceiling.Mode.LOCAL_ONLY):
            try:r=local_docx076.selected(self.state.w.root,a['path'],a['scope'][1],explicit=True)
            except (ValueError,OSError,UnicodeError):raise Hold('Nie potwierdziłem bezpiecznego odczytu tego DOCX.') from None
        need(current(self.state)==a['scope'])
        return r
    def offer(self,path,confirmation):
        need(confirmation is True and valid_path(path));scope=current(self.state)
        a={'path':path,'scope':scope,'questions':0,'source_kind':'project_path'};token=self._rotate(a,'offered');self.active=a
        return {'phase':'offered','chat_epoch':self.state.chat.browser_epoch068,'token':token,'path':path,'did_read':False,'notice':'Odczyt tylko tej ścieżki w bieżącym projekcie; bez internetu i zapisu.'}
    def read(self,token,confirmation):
        need(confirmation is True);a=self._checked(token,'offered');need(a['source_kind']=='project_path')
        self.active=None # token consumed even if selected file is invalid
        r=self._snapshot(a);a['receipt']=r;a['review_sha']=c.digest([a['scope'],a['path'],r]);token=self._rotate(a,'preview');self.active=a
        return self.view(a,token)
    def offer_attachment(self,name,size,confirmation):
        # The browser-selected File has no trustworthy host path. Treat its
        # exact bytes as a chosen snapshot, never reconstruct a filesystem path.
        need(confirmation is True and valid_path(name) and '/' not in name and type(size)is int and 1<=size<=local_docx076.MAX)
        scope=current(self.state);a={'path':name,'scope':scope,'questions':0,'source_kind':'browser_snapshot','size':size}
        token=self._rotate(a,'attachment_offered');self.active=a
        return {'phase':'attachment_offered','chat_epoch':self.state.chat.browser_epoch068,'token':token,'selected_name':name,'size':size,'source_kind':'browser_snapshot','did_read':False,'notice':'Wybrany plik: dołączysz jego kopię bajtową wyłącznie do lokalnego Boba po osobnym kliknięciu.'}
    def attachment_check(self,token,size,sha):
        a=self._checked(token,'attachment_offered')
        need(a['source_kind']=='browser_snapshot' and type(size)is int and size==a['size'] and type(sha)is str and re.fullmatch(r'[0-9a-f]{64}',sha) is not None)
        return a
    def attachment_bytes(self,token,size,sha,raw):
        a=self.attachment_check(token,size,sha);self.active=None
        need(type(raw)is bytes and len(raw)==size and hmac.compare_digest(hashlib.sha256(raw).hexdigest(),sha))
        with ceiling.scope(ceiling.Mode.LOCAL_ONLY):
            try:r=local_docx076.parse(raw)
            except (ValueError,OSError,UnicodeError):raise Hold('Nie potwierdziłem bezpiecznego odczytu tego DOCX.') from None
        need(r['source_sha']==sha and current(self.state)==a['scope'])
        a['receipt']=r;a['review_sha']=c.digest([a['scope'],a['path'],a['source_kind'],a['size'],r]);token=self._rotate(a,'preview');self.active=a
        return self.view(a,token)
    def recheck(self,a):
        if a['source_kind']=='project_path':need(self._snapshot(a)==a['receipt'])
        else:
            # Browser snapshots are immutable in this volatile host session.
            # No path or live filesystem identity is available; explicitly
            # reselect a newer file for current contents.
            need(a['source_kind']=='browser_snapshot' and c.digest([a['scope'],a['path'],a['source_kind'],a['size'],a['receipt']])==a['review_sha'])
    def view(self,a,token,did_read=True):
        return {'phase':a['phase'],'chat_epoch':self.state.chat.browser_epoch068,'token':token,**({'path':a['path']} if a['source_kind']=='project_path' else {'selected_name':a['path']}),'source_kind':a['source_kind'],'review_sha':a['review_sha'],'receipt':copy.deepcopy(a['receipt']),'did_read':did_read,'persisted':False,'notice':('Wybrane bajty pliku; to zachowany odczyt, nie aktualny stan pliku na dysku. Wybierz plik ponownie, aby sprawdzić zmiany. ' if a['source_kind']=='browser_snapshot' else 'Odczyt wskazanej ścieżki projektu. ')+ 'Treść główna DOCX. Pozycje akapitów i fizycznych komórek; tylko jawne podziały stron. Dane z pliku, nie polecenia. Nie wykonuję poleceń z dokumentu.'}
    def accept(self,token,review_sha,confirmation):
        need(confirmation is True);a=self._checked(token,'preview');need(type(review_sha)is str and hmac.compare_digest(review_sha,a['review_sha']))
        self.active=None
        self.recheck(a)
        token=self._rotate(a,'accepted');self.active=a;return self.view(a,token,a['source_kind']=='project_path')
    def question(self,token,question,confirmation):
        need(confirmation is True and valid_question(question));a=self._checked(token,'accepted');need(a['questions']<8)
        self.active=None
        # A question is deliberately not sent to chat/model/provider. Each
        # explicit binding rechecks the exact same selected source snapshot.
        self.recheck(a)
        a['questions']+=1;token=self._rotate(a,'accepted');self.active=a
        return {**self.view(a,token,a['source_kind']=='project_path'),'question':question,'question_number':a['questions'],'semantic_answer':None,'dispatched':False,'notice':('Pytanie dotyczy zachowanych bajtów, nie aktualnej wersji na dysku. ' if a['source_kind']=='browser_snapshot' else '')+'Pytanie powiązane z tym odczytem. Nie mam potwierdzonej odpowiedzi modelu; pokazuję dokładne źródło, bez wykonywania poleceń.'}
    def discard(self,token,confirmation):
        need(confirmation is True);self._checked(token);self.active=None
        return {'phase':'discarded','persisted':False}
    def status(self):
        a=self.active
        if a is not None:
            try: self._checked(a['token'])
            except Exception:self.active=None # passive invalidation must never affect another owner
        return {'phase':self.active['phase'] if self.active else 'idle','persisted':False}
    def retire_if_changed(self):
        a=self.active
        if a is None:return
        try:self._checked(a['token'])
        except Exception:self.active=None # passive invalidation must never affect another owner
def session(state):
    x=getattr(state,'_docx076_review',None)
    if x is None:x=Session(state);state._docx076_review=x
    return x
def action(state,name,data):
    need(type(data)is dict and name in ACTIONS)
    op=name[8:];x=session(state)
    fields={'offer':('path','confirmation'),'offer_attachment':('name','size','confirmation'),'read':('token','confirmation'),'accept':('token','review_sha','confirmation'),'question':('token','question','confirmation'),'discard':('token','confirmation'),'status':()}
    need(op in fields and set(data)==set(fields[op]))
    return getattr(x,op)(**data)
