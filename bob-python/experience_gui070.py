"""Optional explicit local UI method memory. No natural/model route or auto run."""
import os,secrets,sqlite3
from pathlib import Path
from private_experience070 import ProtectedStore,_private_root
from readpilot_experience070 import ReadExperience
from read_pilot_gui070 import pilot
from read_pilot070 import Hold

class Bridge:
    def __init__(self,state,store):
        self.state=state;self.store=store;self.read=None;self.p=None;self.events={};self.generation=secrets.token_hex(16)
    def close(self):
        if self.read:self.read.close()
        self.events.clear();self.read=None;self.p=None;self.generation=secrets.token_hex(16);self.store.close()
    def accept(self,event,kind,token):
        if kind=='manage':event,id,action=event;wanted=(kind,token,id,action)
        else:wanted=(kind,token)
        return isinstance(event,str) and self.events.pop(event,None)==wanted
    def control(self,kind,token,*a):
        # Called only by strict authenticated local UI action below.
        self.events.clear();event=secrets.token_hex(16);self.events[event]=(kind,token,*a);return event
    def current(self):
        p=pilot(self.state)
        if p is not self.p:
            if self.read:self.read.close()
            self.p=p;self.generation=secrets.token_hex(16)
            self.read=ReadExperience(p,None,host_generation=lambda:self.generation,host_accept=self.accept,enabled=True,bank_factory=self.store.bank)
        return self.read.state
def existing(state,create=False):
    old=getattr(state,'_experience070_ui',None)
    if old is not None:return old
    # Merely querying a disabled device does not create its DB/key.
    if not create:
        try:
            if not (_private_root()/'experience.sqlite').is_file():return None
        except ValueError:return None
    b=Bridge(state,ProtectedStore(enabled=True));state._experience070_ui=b;return b
def action(state,name,data):
    if not isinstance(data,dict):raise Hold('Nieprawidłowe działanie pamięci metod.')
    if name=='experience070_status' and data=={}:
        try:
            b=existing(state);status=b.store.status() if b else 'disabled'
            if status=='enabled':
                u=b.current()
                if u.bank is None:return {'state':'unavailable'}
                u.bank._load(allow_empty=True)
            return {'state':status}
        except (ValueError,OSError,sqlite3.Error,TypeError,KeyError,AttributeError):return {'state':'unavailable'}
    if name=='experience070_enable' and data=={'confirmation':True}:
        pilot(state) # already explicitly enabled and protected; never auto create pilot
        b=existing(state,True);ok=b.store.opt_in(explicit=True,retained_scope=False)
        if ok and b.read:b.read.close();b.read=None;b.p=None
        return {'state':b.store.status(),'enabled':ok}
    b=existing(state)
    if b is None:return {'state':'disabled','rows':[]}
    if name=='experience070_erase' and data=={'confirmation':True}:
        if b.read:b.read.close()
        ok=b.store.erase(explicit=True);status=b.store.status();b.close();del state._experience070_ui
        return {'state':status,'erased':ok}
    if b.store.status()!='enabled':return {'state':'unavailable','rows':[]}
    try:u=b.current()
    except (ValueError,OSError,sqlite3.Error):return {'state':'unavailable','rows':[]}
    if name=='experience070_list' and data=={}:return u.list()
    if name=='experience070_offer' and data=={}:return u.offer() or {'state':'held'}
    if name=='experience070_learn' and set(data)=={'challenge','confirmation'} and data['confirmation'] is True:
        t=data['challenge'];return {'receipt_id':u.learn(t,b.control('learn',t))}
    if name=='experience070_manage' and set(data)=={'challenge','id','action','confirmation'} and data['confirmation'] is True:
        t,id,op=data['challenge'],data['id'],data['action']
        return {'changed':u.manage(t,id,op,b.control('manage',t,id,op))}
    if name=='experience070_suggest' and data=={}:return u.suggest() or {'state':'none'}
    if name=='experience070_select' and set(data)=={'challenge','confirmation'} and data['confirmation'] is True:
        t=data['challenge'];return {'advisory_selected':u.select(t,b.control('select',t))}
    raise Hold('Nieznane działanie pamięci metod.')
