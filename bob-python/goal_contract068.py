"""Pure local typed-plan envelope and factual result contract.

This validates shape/integrity/scope labels, NOT semantic authorization.
The owning host adapter must independently authorize and preflight each tool
and its args against the exact user goal. Never execute arbitrary model JSON.
"""
import hashlib,json,re
EFFECTS={"local_read","public_read","local_candidate","review_proposal"}
STATUSES={"verified","inconclusive","failed","needs_input","awaiting_approval"}
NETWORK={"none","public_read","explicit"}
HEX=re.compile(r"[a-f0-9]{64}")
ID=re.compile(r"[A-Za-z0-9_-]{1,48}")
MAX_STEPS=12
def canonical(v):
    return json.dumps(v,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
def digest(v):
    return hashlib.sha256(canonical(v).encode("utf-8")).hexdigest()
def bounded_json(value,limit):
    try:return len(canonical(value).encode("utf-8"))<=limit
    except (ValueError,TypeError,RecursionError):return False
def build(goal_sha,project,steps,*,network="none",max_steps=6):
    """Call only after user-goal authorization and adapter-specific validation."""
    content={"goal_sha":goal_sha,"project":project,"steps":steps,"constraints":{"local_first":True,"network":network,"max_steps":max_steps}}
    plan={**content,"plan_sha":digest(content)}
    if not valid_plan(plan):raise ValueError("Invalid bounded plan")
    return plan
def valid_plan(plan):
    if not isinstance(plan,dict) or set(plan)!={"goal_sha","project","steps","constraints","plan_sha"}:return False
    if not all(isinstance(plan[k],str) and HEX.fullmatch(plan[k]) for k in ("goal_sha","project","plan_sha")):return False
    limits=plan["constraints"];steps=plan["steps"]
    if not isinstance(limits,dict) or set(limits)!={"local_first","network","max_steps"} or limits["local_first"] is not True or not isinstance(limits["network"],str) or limits["network"] not in NETWORK or type(limits["max_steps"]) is not int or not 1<=limits["max_steps"]<=MAX_STEPS:return False
    if not isinstance(steps,list) or not 1<=len(steps)<=limits["max_steps"]:return False
    seen=set()
    for step in steps:
        if not isinstance(step,dict) or set(step)!={"id","tool","args","effect"}:return False
        if not all(isinstance(step[k],str) and ID.fullmatch(step[k]) for k in ("id","tool")) or step["id"] in seen or not isinstance(step["effect"],str) or step["effect"] not in EFFECTS:return False
        if step["effect"]=="public_read" and limits["network"]=="none":return False
        if not isinstance(step["args"],dict) or not bounded_json(step["args"],2048):return False
        seen.add(step["id"])
    try:return bounded_json(plan,32000) and plan["plan_sha"]==digest({k:v for k,v in plan.items() if k!="plan_sha"})
    except (ValueError,TypeError,RecursionError):return False
def step_result(step,status,evidence,message):
    result={"id":step.get("id") if isinstance(step,dict) else None,"status":status,"evidence":evidence,"message":message}
    if not valid_result(step,result):raise ValueError("Invalid bounded step evidence")
    return result
def valid_result(step,result):
    if not isinstance(step,dict) or not isinstance(step.get("id"),str) or not ID.fullmatch(step["id"]) or not isinstance(result,dict) or set(result)!={"id","status","evidence","message"} or result.get("id")!=step.get("id") or not isinstance(result.get("status"),str) or result.get("status") not in STATUSES:return False
    if not isinstance(result["evidence"],dict) or not bounded_json(result["evidence"],4096):return False
    if not isinstance(result["message"],str) or not 1<=len(result["message"])<=1800:return False
    # A proposal is never a successful applied change.
    if step.get("effect")=="review_proposal" and result["status"]=="verified":return False
    return True
