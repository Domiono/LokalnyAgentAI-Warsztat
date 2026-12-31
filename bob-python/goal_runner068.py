"""Checkpointed local read-only task slice on Bob's existing chat worker.

This is not a second scheduler or model process. The host supplies the exact
validated goal plan, typed adapter, independent verification, and local store.
Only verified bounded reports are retained. Interrupted in-flight reads can
be rerun on an explicit resume; completed steps are never automatically rerun.
"""
import json,re,time,uuid
from goal_contract068 import canonical as _json,digest as _sha
MAX_ATTEMPTS=3
MAX_SECONDS=30
MAX_STEPS=6
MAX_STATE=24*1024
KEY='local_goal_checkpoint068'
PHASES=('ready','running','paused','blocked','done')
REASONS=('','cancelled','budget','unverified','attempt_limit')
def _hex(x,n=64):return isinstance(x,str) and re.fullmatch('[a-f0-9]{'+str(n)+'}',x) is not None

def _identity(plan):
    # The shared goal contract validates all typed descriptors first. This
    # independent safety gate rejects any effect this resumable runner cannot
    # guarantee idempotent (including public web reads in this initial scope).
    if not isinstance(plan,dict) or not _hex(plan.get('plan_sha')) or not _hex(plan.get('goal_sha')) or not _hex(plan.get('project')):raise ValueError('goal identity')
    steps=plan.get('steps');constraints=plan.get('constraints')
    if not isinstance(steps,list) or not 1<=len(steps)<=MAX_STEPS or not isinstance(constraints,dict) or constraints.get('local_first') is not True or constraints.get('network')!='none':raise ValueError('local plan only')
    ids=[]
    for step in steps:
        if not isinstance(step,dict) or step.get('effect')!='local_read' or not isinstance(step.get('id'),str) or len(str(step['id']))>48 or step['id'] in ids:raise ValueError('not resumable')
        ids.append(step['id'])
    return {k:plan[k] for k in ('goal_sha','project','plan_sha')},ids

def load(store):
    raw=store.load()
    if raw is None:return None
    if not isinstance(raw,str) or len(raw.encode())>MAX_STATE:raise ValueError('checkpoint size')
    row=json.loads(raw)
    if not isinstance(row,dict) or set(row)!={'id','goal_sha','project','plan_sha','ids','phase','next','inflight','attempts','reports','reason'}:raise ValueError('checkpoint schema')
    if not _hex(row['id'],32) or not _hex(row['goal_sha']) or not _hex(row['plan_sha']) or not _hex(row['project']):raise ValueError('checkpoint identity')
    ids=row['ids'];i=row['next'];n=len(ids) if isinstance(ids,list) else 0
    if not 1<=n<=MAX_STEPS or any(not isinstance(x,str) or len(str(x))>48 for x in ids) or len(set(ids))!=n or type(i) is not int or not 0<=i<=n:raise ValueError('checkpoint order')
    if row['phase'] not in PHASES or row['reason'] not in REASONS or (row['phase']=='done')!=(i==n) or type(row['attempts']) is not int or not 0<=row['attempts']<=MAX_ATTEMPTS:raise ValueError('checkpoint state')
    if row['phase']=='running':
        if i==n or row['inflight']!=ids[i]:raise ValueError('checkpoint inflight')
    elif row['inflight'] is not None:raise ValueError('checkpoint inflight')
    reports=row['reports']
    if not isinstance(reports,list) or len(reports)!=i:raise ValueError('checkpoint reports')
    for j,item in enumerate(reports):
        if not isinstance(item,dict) or set(item)!={'result','sha'} or not isinstance(item['result'],dict) or item['sha']!=_sha(item['result']) or item['result'].get('id')!=ids[j] or item['result'].get('status')!='verified':raise ValueError('checkpoint report integrity')
    return row

def _save(store,row):
    raw=_json(row)
    if len(raw.encode())>MAX_STATE:raise ValueError('checkpoint exceeds bound')
    store.save(raw)  # must raise on failed durable write; never ignore failure

def run(plan,store,adapter,verify,*,validate_plan,validate_result,verify_saved=None,resume=False,cancelled=lambda:False,progress=lambda i,n:None,seconds=MAX_SECONDS,clock=time.monotonic):
    """Cooperative local budget, checked before each bounded adapter call.

    validate_plan and validate_result are shared goal-contract validators;
    adapter and verify are host-owned, never model-originated arbitrary code.
    Caller must own the existing single worker. Store uses durable atomic
    replacement. No new task may overwrite an unfinished one.
    """
    if validate_plan(plan) is not True:raise ValueError("invalid plan contract")
    # Snapshot all typed descriptors before dispatch; callbacks receive copies.
    plan=json.loads(_json(plan))
    identity,ids=_identity(plan)
    if not isinstance(seconds,(int,float)) or not 0<seconds<=MAX_SECONDS:raise ValueError('budget')
    row=load(store)
    if resume:
        if row is None or any(row[k]!=v for k,v in identity.items()) or row['ids']!=ids:raise ValueError('exact original plan required')
        for item,step in zip(row['reports'],plan['steps']):
            if validate_result(step,item['result']) is not True or (verify_saved or verify)(step,item['result']) is not True:raise ValueError('invalid saved result')
        # Completed checkpoint can outlive the final chat/UI commit. A replay
        # validates previously committed evidence but never dispatches, spends
        # an attempt, or changes the checkpoint.
        if row['phase']=='done':return row
    else:
        if row is not None and row['phase']!='done':raise ValueError('unfinished goal')
        row={**identity,'id':uuid.uuid4().hex,'ids':ids,'phase':'ready','next':0,'inflight':None,'attempts':0,'reports':[],'reason':''}
        _save(store,row)
    def pause(reason,phase='paused'):
        row.update(phase=phase,inflight=None,reason=reason);_save(store,row);return row
    if row['attempts']>=MAX_ATTEMPTS:return pause('attempt_limit','blocked')
    row['attempts']+=1
    # Persist consumed resume budget before any potential interruption.
    row.update(phase='ready',inflight=None,reason='');_save(store,row)
    deadline=clock()+seconds
    while row['next']<len(ids):
        if cancelled():return pause('cancelled')
        if clock()>=deadline:return pause('budget')
        i=row['next'];step=plan['steps'][i]
        row.update(phase='running',inflight=ids[i],reason='');_save(store,row)
        progress(i+1,len(ids))
        if cancelled():return pause('cancelled')
        if clock()>=deadline:return pause('budget')
        try:
            r=adapter(json.loads(_json(step)))
            ok=validate_result(step,r) is True and isinstance(r,dict) and r.get('id')==ids[i] and r.get('status')=='verified' and verify(json.loads(_json(step)),r) is True and len(_json(r).encode())<=3000
        except Exception:ok=False
        if not ok:return pause('unverified','blocked')
        # Bound/check before commit; a kill before commit leaves only the prior
        # verified prefix and the exact in-flight read marker.
        row['reports'].append({'result':r,'sha':_sha(r)});row['next']+=1
        row.update(phase='done' if row['next']==len(ids) else 'ready',inflight=None,reason='');_save(store,row)
    return row

def discard(store):
    """Explicit discard only; never called automatically on failed resume."""
    store.clear()
