"""Conservative read-only correlation after one approved dispatch on a fresh task branch."""
import re
def exact_candidate(response, workflow, branch, sha):
    if not isinstance(response,dict):return None
    rows=response.get("workflow_runs")
    if not isinstance(rows,list) or type(response.get("total_count")) is not int or response["total_count"]!=len(rows) or len(rows)>100:return None
    matches=[]
    for row in rows:
        if not isinstance(row,dict):return None
        rid=str(row.get("id",""));wid=str(row.get("workflow_id",""));head=row.get("head_sha");ref=row.get("head_branch");event=row.get("event")
        if not re.fullmatch(r"[1-9][0-9]{0,20}",rid) or not re.fullmatch(r"[1-9][0-9]{0,20}",wid) or not isinstance(head,str) or not re.fullmatch(r"[0-9a-f]{40}",head) or not isinstance(ref,str) or not ref or not isinstance(event,str) or not event:return None
        if wid!=workflow or ref!=branch or head!=sha or event!="workflow_dispatch":continue
        matches.append(rid)
    return matches
