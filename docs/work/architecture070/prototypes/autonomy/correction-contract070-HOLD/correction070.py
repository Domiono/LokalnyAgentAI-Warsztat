"""Typed capability reduction independent of wording. Staged HOLD.
No language parser or model authority: host must independently accept user
intent (e.g. explicit UI choice or separately verified intent binder).
"""
import uuid
import goal_contract068 as c
from personal_memory import sensitive
from project_read import scrub
from auth070 import Auth
from live_goal070 import ticket,snapshot,sha
VERSION='bob-live-correction/1'
DOMAIN=b'BobAI/live-correction070/1\0'
ROLE='revoke_output_show_verified'
def candidate():
    # Advisory only; no paths, approval, shell, URLs, export or effect grants.
    return {'version':VERSION,'intent':ROLE,'retained_effects':['local_read'],'presentation':'chat_only'}
def valid_event(event):
    return isinstance(event,dict) and set(event)=={'id','text'} and isinstance(event['id'],str) and c.ID.fullmatch(event['id']) is not None and isinstance(event['text'],str) and 1<=len(event['text'])<=1000 and not sensitive(event['text']) and scrub(event['text'])==event['text']
def text_sha(event):return sha(event['text'])
class HostCorrectionAuthority:
    """Trusted host scope: signer and accepted-intent callback never model tools.
    Callback receives authenticated current activity and actual user event;
    returns an explicit accepted role or None, not arbitrary descriptor.
    """
    def __init__(self,auth,accept_intent):
        if not isinstance(auth,Auth) or not callable(accept_intent):raise ValueError('host authority required')
        self.auth=auth;self.accept_intent=accept_intent
    def issue(self,live,event,advisory):
        if not valid_event(event) or advisory!=candidate():return None
        _,row=live.load()
        if row is None or row['mode']!='export_proposal' or row['pending'] is None:return None
        # The model's proposal is never authority; this is the independently
        # accepted effect reduction under current exact user request and scope.
        if self.accept_intent(copy_event(event),ticket(row))!=ROLE:return None
        decision={**candidate(),'user_event':event['id'],'user_message_sha':text_sha(event),'old_ticket':ticket(row),'pending_id':row['pending']['id'],'receipt_sha':c.digest(row['receipt'])}
        return self.auth.seal(decision)
def copy_event(e):return {'id':e['id'],'text':e['text']}
def current_decision(dec,event,row):
    expected={**candidate(),'user_event':event['id'],'user_message_sha':text_sha(event),'old_ticket':ticket(row),'pending_id':row['pending']['id'],'receipt_sha':c.digest(row['receipt'])}
    return dec==expected
def apply(live,event,issued,authority):
    """CAS reduction only; one bounded retry if old preview callback wins
    CAS while the same incarnation remains active. No write operation exists.
    """
    if not valid_event(event) or not isinstance(authority,HostCorrectionAuthority):raise ValueError('unconfirmed correction')
    dec=authority.auth.open(issued)
    for _ in range(2):
        raw,row=live.load()
        if row is None or row['mode']!='export_proposal' or row['pending'] is None or not current_decision(dec,event,row):raise ValueError('stale or unauthorized correction')
        receipt=row['receipt']
        try:unchanged=[sha(snapshot(live.chat,p)[0]) for p in receipt['paths']]==receipt['source_sha']
        except (ValueError,OSError,UnicodeError):unchanged=False
        mode='chat_only' if unchanged else 'needs_fresh';goal=text_sha(event);project=row['project']
        nxt={'incarnation':uuid.uuid4().hex,'generation':row['generation']+1,'project':project,'goal_sha':goal,'plan_sha':c.digest({'goal_sha':goal,'project':project,'mode':mode,'paths':receipt['paths']}),'mode':mode,'receipt':receipt,'pending':None,'revoked':{'incarnation':row['incarnation'],'proposal_id':row['pending']['id']}}
        try:live.save(raw,nxt)
        except ValueError:continue # re-read current authenticated row; no blind overwrite
        return ticket(nxt),('Zapis anulowany. '+receipt['report'] if unchanged else 'Zapis anulowany. Pliki zmieniły się; poprzednie porównanie nie jest aktualne.')
    raise ValueError('correction conflict')
