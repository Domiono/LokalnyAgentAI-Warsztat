"""Existing-module missing direct function, bounded structural proof.
An exact named function moved in a conventional package; no fuzzy renaming,
execution, dynamic imports, top-level effects or edits to function bodies.
"""
import ast,re
from python_local_import064 import check
from package_import_repair066 import ID,DECL
from diagnosis_evidence065 import masked
from project_audit052 import safe_label
from project_import_audit065 import resolve
from pathlib import PurePosixPath
def exports(source):
    try:
        tree=check(source)
        found=set()
        for n in tree.body:
            if isinstance(n,ast.Pass):continue
            if not isinstance(n,ast.FunctionDef) or n.decorator_list or n.returns or n.type_comment or getattr(n,"type_params",[]):return None
            args=n.args
            if args.posonlyargs or args.kwonlyargs or args.vararg or args.kwarg or args.defaults or args.kw_defaults or any(a.annotation for a in args.args):return None
            if n.name in found or n.name.startswith("__"):return None
            found.add(n.name)
        return found
    except (ValueError,SyntaxError,RecursionError):return None
def inspect(paths,sources,links,reach,allow,uncertain):
    # Only use existing graph links and exact top-level named imports.
    faults=[]
    for p,line,q in links:
        if p==q or not q.endswith(".py") or q.endswith("/__init__.py"):continue
        parent=str(PurePosixPath(q).parent)
        if parent=="." or parent+"/__init__.py" not in sources:continue
        raw=sources[p].splitlines()
        if line>len(raw):continue
        m=DECL.fullmatch(raw[line-1])
        if not m or "," in m[2]:continue
        name=m[2].split(" as ")[0].strip()
        names=exports(sources[q])
        if names is not None and name not in names:faults.append((p,line,q,m,name,parent))
    if not faults:return None
    report=[f"{safe_label(p)}:{line} — moduł {safe_label(q)} istnieje, ale w jego prostych jawnych definicjach brak funkcji {name}." for p,line,q,m,name,parent in faults[:8]]
    hold="Nie potwierdziłem jednego bezpiecznego przeniesienia symbolu. Nie zmieniłem projektu."
    if not allow or uncertain or len(faults)!=1:return "\n".join(report+[hold]),None,None
    p,line,q,m,name,parent=faults[0]
    if not any(t==p and f!=p for f,_,t in links):return "\n".join(report+[hold]),None,None
    # Empty package init and plain definitions only in inspected siblings. No
    # computed exports, import-time effects, or duplicate function providers.
    init=parent+"/__init__.py"
    if exports(sources[init])!=set():return "\n".join(report+[hold]),None,None
    candidates=[]
    for target,body in sorted(sources.items()):
        if target in (p,q,init) or str(PurePosixPath(target).parent)!=parent:continue
        if not re.fullmatch(ID+r"\.py",PurePosixPath(target).name):return "\n".join(report+[hold]),None,None
        names=exports(body)
        if names is None:return "\n".join(report+[hold]),None,None
        if name in names:
            if any(x.startswith(target[:-3]+"/") for x in paths):return "\n".join(report+[hold]),None,None
            candidates.append(target)
    if len(candidates)!=1:return "\n".join(report+[hold]),None,None
    target=candidates[0];source=sources[p]
    try:
        tree=check(source);level=len(m[1])-len(m[1].lstrip("."));module=m[1].lstrip(".")
        nodes=[n for n in ast.walk(tree) if isinstance(n,ast.ImportFrom) and n.module==module and n.level==level]
        if len(nodes)!=1 or nodes[0] not in tree.body or nodes[0].lineno!=line or len(nodes[0].names)!=1 or nodes[0].names[0].name!=name:return "\n".join(report+[hold]),None,None
        prefix=m[1][:m[1].rfind(".")+1]
        newmodule=prefix+PurePosixPath(target).stem
        if resolve(paths,p,newmodule)!=("found",target):return "\n".join(report+[hold]),None,None
        lines=source.splitlines(keepends=True);old=lines[line-1];lines[line-1]=old[:m.start(1)]+newmodule+old[m.end(1):];new="".join(lines)
        nodes[0].module=newmodule.lstrip(".")
        if ast.dump(tree)!=ast.dump(check(new)):return "\n".join(report+[hold]),None,None
        report.append(f"Jedyna jawna definicja tej funkcji w prostych plikach pakietu jest w {safe_label(target)}. Proponuję przenieść wyłącznie import {m[1]} → {newmodule}; nazwa funkcji i alias pozostają bez zmian. Składnia sprawdzona, działania nie uruchamiałem. Zatwierdź zapis.")
        return "\n".join(report),p,new
    except (ValueError,SyntaxError,RecursionError):return "\n".join(report+[hold]),None,None
