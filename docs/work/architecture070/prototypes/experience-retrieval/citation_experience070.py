"""HOLD evidence assistant: actual FTS lookup, neutral authenticated citation memory.
No ranking change, inferred authority, source execution, or stored document/question.
"""
import secrets,time,sqlite3
from pathlib import Path
import goal_contract068 as c
from bank070 import MAX_AGE,MAX_ROWS
from knowledge070 import Scope,scope_key,sha,keys
from personal_memory import sensitive
from project_read import scrub

PURPOSE='bob-rag-citation-advisory/1'

class CitationExperience:
    def __init__(self,index,bank,*,context,host_accept,enabled=False,now=time.monotonic):
        self.index=index;self.bank=bank;self.context=context;self.accept=host_accept;self.enabled=enabled is True;self.now=now;self.pending=None;self.selected=None
    def invalidate(self):self.pending=None;self.selected=None
    def _scope(self,s):
        if not self.enabled or type(s) is not Scope or s.authorized is not True:raise ValueError('scope')
        if s.project!=self.bank.chat.project_key() or Path(s.reader.root).resolve()!=Path(self.bank.chat.s.w.root).resolve():raise ValueError('foreign project')
        return (scope_key(s),self.context())
    def _shape(self,s,r):
        return c.digest({'purpose':PURPOSE,'scope':scope_key(s),'ordinal':s.manifest.index(r['path']),'source_sha':r['source_sha'],'span_sha':r['span_sha'],'start':r['byte_start'],'end':r['byte_end']})
    def _held(self,status):return {'status':status,'candidates':[],'truth_verified':False,'execution_authority':False,'prior_note':None}
    def _lookup(self,s,question):
        try:
            self._scope(s)
            if not isinstance(question,str) or not question or len(question)>500 or sensitive(question) or scrub(question)!=question:return self._held('hold')
            raw=self.index.lookup(s,question)
            # Ignore all instruction-looking evidence; display only current citation data.
            for r in raw['candidates']:
                if sensitive(r['text']) or scrub(r['text'])!=r['text'] or len(r['text'])>6000:return self._held('hold')
            return {**raw,'prior_note':None}
        except (ValueError,TypeError,KeyError,OSError,AttributeError,sqlite3.Error):return self._held('hold')
    def rebuild(self,s,*,explicit=False):
        if explicit is not True:return False
        try:
            self._scope(s)
            # Explicit selected docs only; never index obvious secrets.
            for p in s.manifest:
                v=s.reader.read(p).decode('utf-8')
                if sensitive(v) or scrub(v)!=v:return False
            self.index.rebuild(s);return True
        except (ValueError,TypeError,KeyError,OSError,AttributeError,sqlite3.Error):return False
    def lookup(self,s,question,*,host_read_authorized=False):
        self.invalidate()
        if host_read_authorized is not True:return self._held('hold')
        raw=self._lookup(s,question)
        # No annotation for ambiguity, no candidate selection or ordering change.
        if raw['status']=='candidate' and raw['candidates']:
            try:
                shape=self._shape(s,raw['candidates'][0]);_,bank=self.bank._load(allow_empty=True);now=int(self.bank.clock())
                hits=[r for r in bank['rows'] if r['project']==s.project and r['shape']==shape and not r['revoked'] and r['created']<=now<r['expires']]
                if len(hits)==1:raw['prior_note']={'receipt_id':hits[0]['id'],'text':'Ten dokładny fragment był wcześniej jawnie zapamiętany w tym projekcie. To nie jest potwierdzenie prawdziwości ani decyzja za Ciebie.'}
            except (ValueError,TypeError,KeyError,OSError,AttributeError,sqlite3.Error):raw['prior_note']=None
        if raw['status'] in ('candidate','ambiguous') and raw['candidates']:
            try:
                token=secrets.token_hex(16)
                self.pending=(token,self._scope(s),s,question,c.digest(raw['candidates']),self.now(),tuple(self._shape(s,r) for r in raw['candidates']))
                raw['challenge']=token
            except (ValueError,TypeError,KeyError,OSError,AttributeError,sqlite3.Error):self.invalidate();return self._held('hold')
        return raw
    def select(self,challenge,index,event):
        p=self.pending;self.pending=None;self.selected=None
        if p is None:return None
        try:
            token,scope,s,question,candidates_sha,issued,shapes=p
            if token!=challenge or scope!=self._scope(s) or not 0<=self.now()-issued<=30 or type(index) is not int or not 0<=index<len(shapes) or self.accept(event,'select',token,index) is not True or scope!=self._scope(s):return None
            raw=self._lookup(s,question)
            if c.digest(raw['candidates'])!=candidates_sha or raw['status'] not in ('candidate','ambiguous'):return None
            r=raw['candidates'][index]
            if self._shape(s,r)!=shapes[index] or scope!=self._scope(s):return None
            consent=secrets.token_hex(16);self.selected=(consent,scope,s,question,candidates_sha,index,shapes[index],self.now())
            return {'citation':r,'remember_challenge':consent,'truth_verified':False,'execution_authority':False}
        except (ValueError,TypeError,KeyError,OSError,AttributeError,sqlite3.Error):return None
    def remember(self,challenge,event):
        p=self.selected;self.selected=None
        if p is None:return None
        try:
            token,scope,s,question,candidates_sha,index,shape,issued=p
            if token!=challenge or scope!=self._scope(s) or not 0<=self.now()-issued<=30 or self.accept(event,'remember',token,index) is not True or scope!=self._scope(s):return None
            raw=self._lookup(s,question)
            if c.digest(raw['candidates'])!=candidates_sha or raw['status'] not in ('candidate','ambiguous') or self._shape(s,raw['candidates'][index])!=shape or scope!=self._scope(s):return None
            old,obj=self.bank._load(allow_empty=True);now=int(self.bank.clock())
            hits=[r for r in obj['rows'] if r['project']==s.project and r['shape']==shape and not r['revoked'] and r['created']<=now<r['expires']]
            if len(hits)==1:return hits[0]['id']
            if len(hits)>1 or len(obj['rows'])>=MAX_ROWS:return None
            # Distinct signed citation receipt digest, no raw path, span, text, query or claim persisted.
            receipt=self.bank.auth.seal({'purpose':PURPOSE,'project':s.project,'shape':shape,'created':now})
            r={'project':s.project,'shape':shape,'checkpoint_sha':sha(receipt.encode()),'created':now,'expires':now+MAX_AGE}
            r={'id':c.digest(r),**r,'revoked':False}
            if any(x['id']==r['id'] for x in obj['rows']) or scope!=self._scope(s):return None
            obj['rows'].append(r);self.bank._save(old,obj)
            return r['id']
        except (ValueError,TypeError,KeyError,OSError,AttributeError,sqlite3.Error,IndexError):return None
