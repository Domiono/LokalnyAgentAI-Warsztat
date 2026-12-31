"""Bind several known observations to their exact local artifact(s).
No model, file access or inferred action. Existing GoalFlow owns execution.
"""
import re
from pathlib import Path
from natural_chat import fold
import paired_goal068 as p
REF=re.compile(r"\b(?:jego|jej|tego (?:pliku|obrazu|modelu|nagrania|archiwum)|tej tabeli)\b")
RISK=re.compile(r"\b(?:popraw\w*|przeslij\w*|udostepnij\w*|przekaz\w*|wykasuj\w*|zmodyfikuj\w*|rozpakuj\w*|wklej\w*|kopiuj\w*|skopiuj\w*|zignoruj\w*|nie sprawdzaj\w*)\b")
FILLER=re.compile(r"[a-z0-9\s,.;:!?-]+")
def has_metric(span):
    t=fold(span)
    return any(re.search(e,t) for _,_,_,e,_ in p.SCHEMAS)
def clean_part(span):
    return " ".join(fold(span).split())
def neutral(span):
    t=clean_part(span)
    return bool(t and FILLER.fullmatch(t) and all(w in p.NEUTRAL for w in p.WORDS.findall(t)))
def interpret(text):
    import goal_flow068 as g
    if not isinstance(text,str) or not text.strip():return None
    paths=g.paths(text)
    if not paths or len(paths)>g.MAX_TARGETS:return None
    if not any(g.lexical_path(x) for x in paths):return None
    if not p.SIGNAL.search(fold(text)):return None
    # Split by existing conversational conjunctions; a bare polite lead/trailer
    # contains no requested operation and may be discarded, not other words.
    spans=[s.strip(" ,;.!?") for s in p.SEPARATOR.split(text) if s.strip(" ,;.!?")]
    spans=[s for s in spans if g.paths(s) or not neutral(s)]
    if not 2<=len(spans)<=18:return None
    refs=[g.paths(s) for s in spans]
    occurrences=sum(len(r) for r in refs)
    explicit_repeat=occurrences>len(paths)
    if not any(has_metric(s) for s in spans):return None
    # Do not replace established independent-file plans. We only own the
    # extra scope of a group sharing one artifact, or an explicit backreference.
    hint=explicit_repeat or any(not r and REF.search(clean_part(s)) for r,s in zip(refs,spans))
    if len(paths)==1 and any(not r for r in refs) and sum(has_metric(s) for s in spans)>=2:hint=True
    if refs and not refs[0] and has_metric(spans[0]):hint=True
    for i,(r,s) in enumerate(zip(refs,spans)):
        if r or not has_metric(s):continue
        prior=next((x[0] for x in reversed(refs[:i]) if len(x)==1),None)
        if prior:
            # Same adapter can report its multiple fields already; leave
            # those existing paired goals untouched. Different tool request
            # without a clear target requires explicit scope.
            j=max(j for j in range(i) if refs[j]==(prior,))
            a=p.metric(spans[j],prior)[0];b=p.metric(REF.sub(" ",clean_part(s)),prior)[0]
            if b and a!=b:hint=True
    if not hint:return None
    def hold(reason="grouped_scope"):return g.Goal("hold",(),(),reason)
    if not g.valid_text(text) or not all(g.lexical_path(x) for x in paths):return hold()
    clean=g.NEGATED.sub(" ",g.PATH.sub(" ",fold(text)))
    clean=re.sub(r"\bwykonaj (?:lokalne |podstawowe )?(?:sprawdzenie|analize|kontrole)\b","sprawdz",clean)
    if any(x.search(clean) for x in (g.ADVICE,g.NONREAD,g.WRITE,g.EXTERNAL,g.SECOND_ACTION,g.RUNTIME,g.COMPARE,p.NO_GOAL,RISK)) or re.search('[„“”`«»"]',text):return hold()
    pairs=[];previous=None
    for i,(span,rs) in enumerate(zip(spans,refs)):
        if len(rs)>1:return hold()
        if rs:
            path=rs[0];previous=path
        else:
            t=clean_part(span)
            if p.SHARED.search(t):return hold()
            if REF.search(t):
                if previous is None:return hold()
                path=previous
            elif len(paths)==1:path=paths[0]
            elif previous is None:
                # A leading metric group binds to the first subsequently
                # named artifact, not to an arbitrary other file.
                path=next((r[0] for r in refs[i+1:] if len(r)==1),None)
                if path is None:return hold()
            else:
                # A same-adapter follow-on field is already returned by the
                # immediately previous observation, so it adds no authority.
                # A different tool without a clear target remains ambiguous.
                follow_kind=p.metric(t,previous)[0]
                if not pairs or pairs[-1]!=(follow_kind,previous):return hold()
                path=previous
            span=REF.sub(" ",t)
        kind,_,_=p.metric(span,path)
        if not kind or not p.compatible(kind,path):return hold()
        pair=(kind,path)
        if pair not in pairs:pairs.append(pair)
    if len(pairs)>g.MAX_STEPS:return hold("grouped_limit")
    targets=tuple(path for _,path in pairs);kinds=tuple(kind for kind,_ in pairs)
    # A shared artifact must actually have multiple distinct observations,
    # not a duplicate spelling of one measurement.
    if len(set(targets))==len(targets) or len(set(kinds))<2:return None
    return g.Goal("paired",targets,tuple(dict.fromkeys(Path(x).suffix.lower() for x in targets)),"grouped_observations",paired=kinds)
