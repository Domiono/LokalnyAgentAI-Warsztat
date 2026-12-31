"""HOLD: model-independent typed local measurement review, no HTTP or app integration.
The host (not a model) provides an independently confirmed exact goal, selected directory,
file rows and criteria. Proposals are inert; only an explicit host review can read.
Uses existing bounded handle-based snapshot and report adapters and typed outcome verifier.
"""
import hashlib,hmac,io,secrets,time,unicodedata
from pathlib import Path
import goal_contract068 as c,goal_flow068 as g,outcome070 as o
import png_info052,wav_check055,csv_check053,json_keys052
from personal_memory import sensitive
from project_read import scrub
from auth070 import Auth

DOMAIN=b'BobAI/reviewed-local070/1\0'
class Hold(ValueError):pass

def report(step,raw):
    p=step['args']['path'];t=step['tool']
    if t=='png':text=png_info052.report(raw[:33],len(raw))
    elif t=='wav':text=wav_check055.report_stream(io.BytesIO(raw))
    elif t=='csvstructure':text=csv_check053.report(raw.decode('utf-8','strict'))
    elif t=='json':text=p+': '+json_keys052.check(raw.decode('utf-8','strict'))+' Nie zapisałem zmian ani nie ujawniam wartości.'
    else:raise Hold('unknown adapter')
    if g.verified_report(text,t,p)[0]!='returned' or sensitive(text) or scrub(text)!=text:raise Hold('unverified adapter')
    return c.step_result(step,'verified',{'source_sha':hashlib.sha256(raw).hexdigest(),'report_sha':c.digest(text),'step_sha':c.digest(step)},text)

class ReviewedLocal:
    def __init__(self,state,key,*,now=lambda:int(time.time())):
        self.state=state;self.chat=state.chat;self.auth=Auth(key,DOMAIN);self.now=now;self.pending=None
    def scope(self,project,paths):
        return project==self.chat.project_key() and len({p.casefold() for p in paths})==len(paths) and all(g.lexical_path(p) and not any(unicodedata.category(x) in ('Cc','Cf','Cs') for x in p) for p in paths)
    def current(self):
        last=self.chat.db.execute('SELECT id,role,content FROM chat_messages ORDER BY id DESC LIMIT 1').fetchone()
        return c.digest([list(last) if last else None,self.chat.db.total_changes])
    def preview(self,goal,selected,host_rows,proposal,*,explicit_host_review=False):
        if explicit_host_review is not True or not g.valid_text(goal):raise Hold('no host review')
        if not isinstance(host_rows,dict) or set(host_rows)!={'outcome','observations','criteria'}:raise Hold('review format')
        if not c.bounded_json(host_rows,16000):raise Hold('review size')
        spec={'goal_sha':g.sha(goal),'project':self.chat.project_key(),**host_rows}
        if not c.bounded_json(proposal,16000) or c.canonical(proposal)!=c.canonical(spec):raise Hold('typed proposal disagreement')
        p=o.prepare(spec,selected,proposal,self.scope)
        if p['status']!='ready':raise Hold('unbound reviewed goal: '+str(p.get('missing')))
        row={'id':secrets.token_hex(16),'spec':o.copy(spec),'selected':list(selected),'goal_sha':g.sha(goal),'anchor':self.current(),'expires':self.now()+120,'binding_sha':p['binding_sha']}
        token=self.auth.seal(row);self.pending=(token,row)
        return {'token':token,'plan':p['binding']['plan'],'review':o.copy(spec),'source_read':False,'network':False}
    def snapshot(self,path):
        import os
        if os.name=='nt':from snapshot_windows070 import permitted
        else:from snapshot070 import permitted
        return permitted(self.state.w.root,path)[0]
    def select(self,token,goal,*,explicit_host_confirmation=False,after_read=lambda _:None):
        if explicit_host_confirmation is not True or self.pending is None:raise Hold('no selection')
        expected,row=self.pending
        if not isinstance(token,str) or not hmac.compare_digest(token.encode(),expected.encode()) or self.auth.open(token)!=row:raise Hold('foreign token')
        if not g.valid_text(goal) or g.sha(goal)!=row['goal_sha'] or self.now()>row['expires'] or self.current()!=row['anchor']:raise Hold('stale goal')
        spec=row['spec'];selected=row['selected'];p=o.prepare(spec,selected,spec,self.scope)
        if p.get('binding_sha')!=row['binding_sha']:raise Hold('stale scope')
        self.pending=None  # exact reviewed token consumed before any read
        results={};seen={};reads=0
        try:
            for s in p['binding']['plan']['steps']:
                path=s['args']['path'];raw=self.snapshot(path);reads+=1
                res=report(s,raw);seen[s['id']]=(path,res['evidence']['source_sha'],res['evidence']['report_sha']);results[s['id']]=res
                after_read(s)
            # Independently re-read exact handle-bound sources after the full batch;
            # no successful result if one source or accepted conversation changed.
            verified={}
            for s in p['binding']['plan']['steps']:
                path,digest,rd=seen[s['id']];raw=self.snapshot(path);reads+=1
                value=report(s,raw)
                if value!=results[s['id']] or value['evidence']['source_sha']!=digest or value['evidence']['report_sha']!=rd:raise Hold('source changed')
                verified[s['id']]=value
            if self.current()!=row['anchor'] or not self.scope(spec['project'],tuple(selected)):raise Hold('scope changed during the operation')
            v=o.finalize(p,spec,selected,results,lambda s,r:verified.get(s['id'])==r,self.scope)
            if v.get('status')!='verified':raise Hold('incomplete outcome')
            return {**v,'read_count':reads,'unique_sources':len(seen),'network':False,'writes':False}
        except (ValueError,OSError,UnicodeError,TypeError,KeyError):
            return {'status':'inconclusive','read_count':reads,'network':False,'writes':False}
