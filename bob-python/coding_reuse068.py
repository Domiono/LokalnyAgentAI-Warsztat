"""Find an exact, existing local pure function before constructing new formula.
Only independent numeric test evidence and the existing composition evaluator
can justify a reviewed delegate. No imports executed, no helper changed.
"""
import re
from pathlib import PurePosixPath
import helper_composition066 as compose
import diagnosis
from diagnosis_evidence065 import masked,tokens
from example_repair059 import diverse
from project_audit052 import safe_label
from project_import_audit065 import resolve
def linked(path,sources,paths,name=None):
    from python_imports052 import IMPORT,FROM
    out=[]
    for p,s in sorted(sources.items()):
        if p==path:continue
        for i,line in enumerate(masked(s,".py"),1):
            m=IMPORT.fullmatch(line) or FROM.fullmatch(line)
            if m and resolve(paths,p,m[1])==("found",path):
                out.append((p,i));break
    return out
def related(path,sources,paths):
    return [f"{safe_label(p)}:{i} (jawny import)" for p,i in linked(path,sources,paths)[:8]]
def protected_caller(path,sources,paths,project,regular,composed):
    from example_memory059 import checked,key
    import coding_workflow068 as workflow
    a,b=checked(regular),checked(composed)
    for p,_ in linked(path,sources,paths):
        if diagnosis.is_test(p):continue
        if key(project,p) in a or key(project,p) in b:return True
        if any(c in paths for c in workflow.companion(p,list(sources))):return True
        if any(diagnosis.is_test(q) for q,_ in linked(p,sources,paths)):return True
    return False
def find(path,source,paths,sources,goal,bundles):
    if not path.endswith(".py") or not bundles or any(not getattr(b,"numeric_rows",None) or getattr(b,"composed",False) for b in bundles):return []
    rows=[row for b in bundles for row in b.numeric_rows]
    if not diverse(rows):return []
    try:f,params,rawrows=compose.simple(source)
    except (ValueError,TypeError,SyntaxError,RecursionError):return []
    # Numeric sample agreement alone is not semantic evidence; require names or
    # actual goal identifiers to connect the local helper to this task.
    terms=tokens(f.name)|set(diagnosis.keywords(goal));alias="bob_local_rule"
    if alias in params or alias==f.name:return []
    lines=source.splitlines(keepends=True)
    locs=[i for i,l in enumerate(lines) if l.rstrip("\r\n")==rawrows[0]]
    returns=[(i,m) for i,l in enumerate(lines) if (m:=compose.RET.fullmatch(l))]
    if len(locs)!=1 or len(returns)!=1:return []
    at=locs[0];ret,m=returns[0]
    if ret<=at:return []
    found=[]
    for helper,body in sorted(sources.items()):
        if helper==path or diagnosis.is_test(helper) or not helper.endswith(".py"):continue
        try:
            g,gparams,_=compose.simple(body)
            if f.params!=g.params or f.ret!=g.ret or not (tokens(g.name)&terms):continue
            module=".".join(PurePosixPath(helper).with_suffix("").parts)
            if module.startswith("src."):module=module[4:]
            if compose.module_path(module,paths,sources)!=helper:continue
            # Reuse actual existing function by import; never copy its body.
            new_lines=list(lines)
            new_lines[ret]=m[1]+alias+"("+", ".join(params)+")"+m[3]
            newline="\r\n" if lines[at].endswith("\r\n") else "\n"
            new_lines.insert(at,f"from {module} import {g.name} as {alias}"+newline)
            new="".join(new_lines)
            synthetic,used=compose.compose(path,paths,sources,{path:new})
            if used!={helper}:continue
            if all(b.evaluate(synthetic)==["pass"]*len(b.baseline) for b in bundles):
                found.append((helper,g.name,new))
        except (ValueError,TypeError,SyntaxError,ArithmeticError,RecursionError,KeyError):continue
    return found
