"""HOLD: explicit fresh current typed criterion graph; no natural chat route/model.
No historical receipt reuse; every selected observation is freshly verified.
"""
import secrets,time
import goal_contract068 as c,goal_acceptance069 as a,goal_flow068 as g
import outcome070 as outcome,providers070 as providers,controller070 as ctl
from auth070 import Auth
from program_adapters import safe_path
SUPPORTED={'png','wav','csvstructure'}
KEY='fresh_criteria_graph070_HOLD'
DOMAIN=b'BobAI/fresh-criteria-graph070/1\0'
class Hold(ValueError):pass

def compile_current(chat,body,*,explicit_fresh_host=False):
    """Use existing exact criterion body grammar, no new phrase aliases.
    Host separately chooses current local inspection, not historical assessment.
    Body contains the user's exact literal criteria only.
    """
    if explicit_fresh_host is not True or not g.valid_text(body) or a.looks(body):return None
    # The prefix is a private adapter normalization for the existing complete
    # criterion parser; no historical read/result or authority from its words.
    crit=a.parse('Czy te wyniki spełniają warunki: '+body)
    if not crit or any(x[1] not in SUPPORTED for x in crit):return None
    project=chat.project_key();goal_sha=g.sha('fresh criteria070\n'+body);selected=[];observations=[];rules=[]
    for i,(path,tool,label,op,want,_) in enumerate(crit):
        if path not in selected:selected.append(path)
        sid='o'+str(i+1);observations.append({'id':sid,'path':path,'tool':tool,'metric':label});rules.append({'lhs':sid,'relation':op,'rhs':{'literal':list(want)}})
    if set(g.paths(body))!=set(selected):return None
    def scope(p,paths):
        if p!=chat.project_key() or tuple(selected)!=paths:return False
        try:
            for path in paths:
                if not g.lexical_path(path):return False
                safe_path(chat.s.w.root,path)
            return True
        except (ValueError,OSError):return False
    spec={'goal_sha':goal_sha,'project':project,'outcome':'compare','observations':observations,'criteria':rules}
    prepared=outcome.prepare(spec,selected,spec,scope)
    if prepared['status']!='ready':return None
    raw_steps=prepared['binding']['plan']['steps']
    # Existing outcome compiler supplies unique source observations, not guessed
    # free-form paths. The actual dependency provider appends criteria by source ID.
    if len(raw_steps)+len(crit)>6:return None
    steps=[g.Step(s['tool'],s['args']['path'],s['args']['path']) for s in raw_steps]
    pair=providers.build_bound(chat,goal_sha,steps,crit)
    if not pair:return None
    plan,reg=pair
    if not ctl.valid_plan(plan,reg,plan) or plan['contract']['project']!=project or not scope(project,tuple(selected)):return None
    mapping=prepared['binding']['observation_steps']
    checks=[s for s in plan['contract']['steps'] if s['tool']=='inspect_receipt']
    if len(checks)!=len(observations) or any(s['args']['source_id']!=mapping[o['id']] for s,o in zip(checks,observations)):return None
    return plan,reg

class FreshSession:
    """Optional host review/execute boundary. No model or existing UI hook."""
    def __init__(self,chat,key,context,*,enabled=False,now=time.monotonic):
        self.chat=chat;self.context=context;self.enabled=enabled is True;self.now=now;self.pending=None;self.busy=False
        self.auth=Auth(key,DOMAIN) if self.enabled else None
    def scope(self):
        value=self.context()
        if not isinstance(value,str) or not value:raise Hold('host context')
        return self.chat.project_key(),value
    def review(self,body,*,explicit_current_local=False):
        self.pending=None
        if not self.enabled or self.busy or explicit_current_local is not True:return None
        before=self.scope();pack=compile_current(self.chat,body,explicit_fresh_host=True)
        if not pack or self.scope()!=before:return None
        p,_=pack;t=secrets.token_hex(16);self.pending=(t,g.sha(body),before,ctl.copy(p),self.now())
        reads=[s for s in p['contract']['steps'] if s['tool']!='inspect_receipt']
        criteria=[s for s in p['contract']['steps'] if s['tool']=='inspect_receipt']
        return {'token':t,'status':'advisory_only','source_read':False,'network':False,'reads':len(reads),'criteria':len(criteria),'plan':ctl.copy(p)}
    def execute(self,token,body,*,explicit_selection=False,cancelled=lambda:False,progress=lambda _:None):
        old=self.pending;self.pending=None
        if not self.enabled or self.busy or explicit_selection is not True or old is None:return None
        try:
            t,digest,scope,wanted,issued=old
            if token!=t or not isinstance(body,str) or g.sha(body)!=digest or self.scope()!=scope or not 0<=self.now()-issued<=120:return None
            pack=compile_current(self.chat,body,explicit_fresh_host=True)
            if not pack or pack[0]!=wanted or self.scope()!=scope:return None
            plan,reg=pack;store=ctl.Store(self.chat,self.auth,KEY);self.busy=True
            def stop():return cancelled() or self.scope()!=scope
            row=ctl.run(plan,reg,store,expected=wanted,cancelled=stop,progress=progress)
            if row['phase']!='done' or stop():return {'status':'held','source_read':None}
            checked=ctl.read_state(store.load(),plan,reg,self.auth)
            if checked!=row or self.scope()!=scope or any(x['status']!='verified' for x in checked['steps']):return {'status':'held','source_read':None}
            criteria=[s['result']['evidence']['criterion_met'] for p,s in zip(plan['contract']['steps'],checked['steps']) if p['tool']=='inspect_receipt']
            return {'status':'verified','source_read':True,'source_criteria':criteria,'receipt_sha':c.digest(checked),'result':checked}
        except (ValueError,TypeError,KeyError,AttributeError,OSError):return None
        finally:self.busy=False
