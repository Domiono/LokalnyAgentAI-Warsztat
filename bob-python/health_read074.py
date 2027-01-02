"""Experimental existing ReadPilot compiler; not a new route or store."""
import os,time,stat
from pathlib import Path
import goal_flow068 as g,goal_contract068 as c,providers070 as providers,controller070 as ctl
MODE='exact_health074'
def root_identity(chat):
    root=Path(chat.s.w.root)
    # Windows QA candidate: exact canonical local root identity; actual native NTFS handle/reparse and no-share validation remain in snapshot_windows070.permitted(expected_root=...).
    if os.name not in ('posix','nt') or root.resolve(strict=True)!=root:return None
    s=root.stat(follow_symlinks=False)
    if os.name=='nt' and (not hasattr(s,'st_file_attributes') or s.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT or s.st_ino<=0):return None
    return [s.st_dev,s.st_ino] if stat.S_ISDIR(s.st_mode) else None
def compile_goal(chat,text,stop):
    try:
        if not g.valid_text(text):return None
        goal=g.interpret(text)
        if goal is None or goal.mode!='health' or not 2<=len(goal.targets)<=6 or len({p.casefold() for p in goal.targets})!=len(goal.targets):return None
        if any(Path(p).suffix.lower() not in ('.png','.wav','.csv') for p in goal.targets):return None
        steps,err=g.preflight(chat,goal,goal.targets,{},exact=True)
        if err or len(steps)!=len(goal.targets) or tuple(s.path for s in steps)!=goal.targets:return None
        identity=root_identity(chat)
        if identity is None:return None
        spec={'goal_sha':g.sha(text),'project':chat.project_key(),'outcome':'health_read','root_identity':identity}
        pair=providers.build_bound(chat,spec['goal_sha'],steps,[],health_identity=tuple(identity),fatal=stop)
        if not pair or not ctl.valid_plan(pair[0],pair[1],pair[0]):return None
        return pair[0],pair[1],spec,list(goal.targets)
    except (ValueError,OSError,TypeError):return None
