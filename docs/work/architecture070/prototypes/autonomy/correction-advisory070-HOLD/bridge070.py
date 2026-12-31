"""One-use host-owned cancellation challenge; sparse advisory no authority.
Actual explicit UI/CLI choice is separate from natural/model inference.
"""
import contextlib,time,uuid
import goal_contract068 as c
from auth070 import Auth
from controller070 import Store
from live_goal070 import ticket
from correction070 import HostCorrectionAuthority,ROLE,candidate,apply,valid_event,text_sha
VERSION='bob-cancel-challenge/1'
DOMAIN=b'BobAI/cancel-challenge070/1\0'
KEY='live_cancel_challenge070_HOLD'
OPTIONS={'cancel_output':'Anuluj zapis i pokaż różnice','keep_task':'Nie zmieniaj zadania'}
class TxStore(Store):
    """Same connection, outer BEGIN IMMEDIATE owns atomic commit."""
    def cas(self,old,new):
        if not self.db.in_transaction:raise ValueError('host transaction required')
        if old is None:return self.db.execute('INSERT OR IGNORE INTO chat_options(name,value) VALUES(?,?)',(self.key,new)).rowcount==1
        return self.db.execute('UPDATE chat_options SET value=? WHERE name=? AND value=?',(new,self.key,old)).rowcount==1
@contextlib.contextmanager
def tx(live,choice_auth):
    """Serializes ingress/choice/active-goal CAS in one database transaction."""
    saved=live.store;db=saved.db
    if db.in_transaction:raise ValueError('busy transaction')
    db.execute('BEGIN IMMEDIATE')
    try:
        live.store=TxStore(live.chat,saved.auth,saved.key)
        yield TxStore(live.chat,choice_auth,KEY)
        db.commit()
    except BaseException:
        db.rollback();raise
    finally:live.store=saved
def valid_challenge(row):
    return isinstance(row,dict) and set(row)=={'version','epoch','id','ticket','receipt_sha','pending_id','ingress_id','ingress_sha','status','expires','question'} and row['version']==VERSION and type(row['epoch']) is int and row['epoch']>=1 and type(row['expires']) is int and row['status'] in ('awaiting_advice','open','consumed','invalidated') and row['question'] in ('cancel','uncertain') and isinstance(row['id'],str) and c.ID.fullmatch(row['id']) is not None and isinstance(row['ingress_id'],str) and c.ID.fullmatch(row['ingress_id']) is not None and isinstance(row['pending_id'],str) and c.ID.fullmatch(row['pending_id']) is not None and isinstance(row['ticket'],dict) and set(row['ticket'])=={'incarnation','generation','project','goal_sha','plan_sha'} and isinstance(row['receipt_sha'],str) and c.HEX.fullmatch(row['receipt_sha']) is not None and c.HEX.fullmatch(row['ingress_sha']) is not None
def load(store):
    raw=store.load()
    if raw is None:return raw,None
    row=store.auth.open(raw)
    if not valid_challenge(row):raise ValueError('invalid challenge')
    return raw,row
def save(store,raw,row):
    if not valid_challenge(row) or not store.cas(raw,store.auth.seal(row)):raise ValueError('challenge CAS')
def current(row,live):
    return live is not None and live['mode']=='export_proposal' and live['pending'] is not None and row['ticket']==ticket(live) and row['pending_id']==live['pending']['id'] and row['receipt_sha']==c.digest(live['receipt'])
class Bridge:
    def __init__(self,live,challenge_auth,correction_auth,advisor,now=lambda:int(time.time())):
        if not isinstance(challenge_auth,Auth) or not isinstance(correction_auth,Auth):raise ValueError('host auth')
        self.live=live;self.challenge_auth=challenge_auth;self.correction_auth=correction_auth;self.advisor=advisor;self.now=now
    def begin_ingress(self,event):
        if not valid_event(event):raise ValueError('private or invalid user event')
        # Persist ingress first, BEFORE advisory inference. A slow old model
        # response can never establish a newer epoch than a later user turn.
        with tx(self.live,self.challenge_auth) as store:
            raw,prior=load(store);_,live=self.live.load()
            if live is None or live['mode']!='export_proposal':
                if prior is not None and prior['status'] in ('open','awaiting_advice'):
                    prior['status']='invalidated';save(store,raw,prior)
                return None
            row={'version':VERSION,'epoch':1 if prior is None else prior['epoch']+1,'id':uuid.uuid4().hex,'ticket':ticket(live),'receipt_sha':c.digest(live['receipt']),'pending_id':live['pending']['id'],'ingress_id':event['id'],'ingress_sha':text_sha(event),'status':'awaiting_advice','expires':self.now()+120,'question':'uncertain'}
            save(store,raw,row)
        return {'id':row['id'],'epoch':row['epoch'],'ingress_id':row['ingress_id'],'ingress_sha':row['ingress_sha']}
    def finish_advice(self,handle,event,advice):
        if not valid_event(event) or not isinstance(handle,dict) or not isinstance(advice,dict):return {'kind':'held','text':'Nie potwierdziłem aktualnego wyboru.'}
        with tx(self.live,self.challenge_auth) as store:
            raw,row=load(store);_,live=self.live.load()
            if row is None or row['status']!='awaiting_advice' or handle!={k:row[k] for k in ('id','epoch','ingress_id','ingress_sha')} or event['id']!=row['ingress_id'] or text_sha(event)!=row['ingress_sha'] or row['expires']<self.now() or not current(row,live):
                return {'kind':'superseded'} # no stale question or success UI
            # Fixed choices always capability-reducing; advisory only chooses wording.
            score=advice.get('confidence',0);margin=advice.get('margin',0)
            confident=advice.get('role')=='cancel' and isinstance(score,(int,float)) and isinstance(margin,(int,float)) and score>=0.50 and margin>=0.15
            question='cancel' if confident else 'uncertain';row.update(status='open',question=question)
            save(store,raw,row)
        return {'kind':'choice','id':row['id'],'epoch':row['epoch'],'text':'Anulować oczekujący zapis i pokazać różnice w rozmowie?' if question=='cancel' else 'Co zrobić z oczekującym zapisem?','options':[{'id':k,'label':v} for k,v in OPTIONS.items()]}
    def ingest_text(self,event):
        handle=self.begin_ingress(event)
        if handle is None:return {'kind':'no_active_export'}
        # Actual inferred role only selects prompt wording. No output authority.
        try:advice=self.advisor.suggest(event['text'])
        except Exception:advice={'role':'hold'}
        return self.finish_advice(handle,event,advice)
    def _accepted_control(self,live,event_id,original_ticket):
        # Trusted host control event, not free text or arbitrary model advisory.
        e={'id':event_id,'text':OPTIONS['cancel_output']}
        if not valid_event(e):raise ValueError('control event')
        authority=HostCorrectionAuthority(self.correction_auth,lambda event,t:ROLE if event==e and t==original_ticket else None)
        decision=authority.issue(live,e,candidate())
        if decision is None:raise ValueError('control held')
        return apply(live,e,decision,authority)
    def choose(self,challenge_id,choice_id,control_event_id):
        """Invoke solely from verified host UI selection; never model tool."""
        if choice_id not in OPTIONS or not isinstance(control_event_id,str) or not c.ID.fullmatch(control_event_id):raise ValueError('unrecognized host control')
        with tx(self.live,self.challenge_auth) as store:
            raw,row=load(store);_,live=self.live.load()
            if row is None or row['status']!='open' or row['id']!=challenge_id or row['expires']<self.now() or row['ingress_id']==control_event_id or not current(row,live):raise ValueError('stale choice')
            row['status']='consumed';save(store,raw,row)
            if choice_id=='keep_task':return {'kind':'kept','text':'Nie zmieniam zadania; zapis nie został wykonany.'}
            new,msg=self._accepted_control(self.live,control_event_id,row['ticket'])
            return {'kind':'cancelled','text':msg,'ticket':new}
    def direct_cancel(self,expected_ticket,control_event_id):
        """Explicit cancel button: no second confirmation or classifier."""
        with tx(self.live,self.challenge_auth) as store:
            raw,row=load(store);_,live=self.live.load()
            if live is None or live['mode']!='export_proposal' or expected_ticket!=ticket(live):raise ValueError('stale control')
            if row is not None and row['status'] in ('open','awaiting_advice'):
                row['status']='invalidated';save(store,raw,row)
            new,msg=self._accepted_control(self.live,control_event_id,expected_ticket)
            return {'kind':'cancelled','text':msg,'ticket':new}
