"""Path-free visible role recipes. A received code is a proposal, not proof."""
import re
from natural_chat import fold
import goal_workflow_shape068 as shape
PREFIX='B69-'
KEY='portable_confirm069'
def roles_code(row):
    if not shape.verified_shape(row) or row.get('mode')!='paired' or not shape.valid_roles(row.get('steps'),row.get('types'),'paired'):return None
    return PREFIX+'+'.join(t[1:].upper()+'-'+k.upper() for t,(_,k) in zip(row['types'],row['steps']))
def export_name(text):
    if not isinstance(text,str) or len(text)>400:return None
    m=re.fullmatch(r'(?iu)poka[zż] kod sposobu\s+(.+)',text.strip().rstrip('.!?'))
    return (shape.label(m[1]) or '') if m else None
def export(raw,project,name,clock):
    r=next((x for x in shape.records(raw,clock) if x['project']==project and x.get('name')==name),None)
    code=roles_code(r) if r else None
    if not code:return 'Nie mam takiego sprawdzonego nazwanego sposobu w tym projekcie.'
    return 'Kod sposobu: '+code+'\nSkopiuj go na drugie urządzenie. Napisz „Sprawdź kod sposobu '+code+': [nowe pliki w tej samej kolejności]”. To tylko typy odczytów, bez nazw plików, wyników, nazwy sposobu i identyfikatora projektu. Na drugim urządzeniu Bob pokaże plan do potwierdzenia; po rzeczywistym sprawdzeniu możesz go zapamiętać.'
def parse(text):
    if not isinstance(text,str) or len(text)>1600:return None
    if not re.match(r'(?iu)^sprawd[źz](?: mi)? kod sposobu\b',text.strip()):return None
    m=re.fullmatch(r'(?iu)sprawd[źz](?: mi)? kod sposobu\s+(B69-[A-Za-z0-9+\-]{1,140}):\s*(.+)',text.strip().rstrip('.!?'))
    if not m:return ()
    import goal_flow068 as g
    code=m[1].upper()
    targets=g.target_reply(m[2])
    if not g.valid_text(text) or not targets or not 2<=len(targets)<=6 or len(g.PATH.findall(m[2]))!=len(targets):return ()
    pairs=code[len(PREFIX):].split('+')
    if len(pairs)!=len(targets):return ()
    sig=shape.types(targets);roles=[]
    for i,word in enumerate(pairs):
        q=word.lower().split('-')
        if len(q)!=2 or '.'+q[0]!=sig[i]:return ()
        roles.append([i,q[1]])
    if not shape.valid_roles(roles,sig,'paired'):return ()
    return tuple(targets),tuple(r[1] for r in roles)
