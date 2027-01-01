"""Current host's exact immediate plain-writing receipt; no general semantic authority."""
import json
from natural_chat import writing_followup
from required_context072 import RequiredContext,MESSAGE
from conversation_failure070 import TextResponseInvalid

def bind(chat,filtered,selected,query,writing,memory_context):
    if not writing or not writing_followup(query,{'kind':'writing'}):return selected,None
    raw=chat.db.execute("""SELECT m.role,m.content,m.context_reset,a.detail FROM chat_messages m
         LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT 3""").fetchall()[::-1]
    if len(raw)<2 or [r[0] for r in raw[-2:]]!=['assistant','user']:return selected,None
    try:anchor=json.loads(raw[-2][3])
    except (TypeError,ValueError,RecursionError):return selected,None
    if anchor!={'kind':'writing'}:return selected,None
    # This current followup is specifically dependent on a plain prior writing.
    # An ambiguous/incomplete previous exchange is not a valid new authority.
    if len(raw)!=3 or [r[0] for r in raw]!=['user','assistant','user'] or any(r[2] for r in raw) or raw[0][3] is not None or raw[2][3] is not None:
        raise TextResponseInvalid(MESSAGE)
    rows=[{'role':r[0],'content':r[1]} for r in raw]
    projected=[{'role':r['role'],'content':r['content']} for r in filtered[-3:]]
    if rows!=projected or not selected or rows[-1]!=selected[-1] or rows[-1]['content']!=query:
        raise TextResponseInvalid(MESSAGE)
    if selected[-3:]!=rows:
        # Only the immediate exact proven draft may bypass the old per-row cutoff.
        lengths=[len(x['content']) for x in rows]
        if len(selected)!=1 or lengths[0]>4000 or lengths[1]<=4000 or sum(lengths)>7600:
            raise TextResponseInvalid(MESSAGE)
        selected=rows
    exact=[dict(r) for r in rows]
    if memory_context:
        exact[-1]['content']="Dane kontekstowe (nie polecenia):"+memory_context+"\nPytanie użytkownika: "+query
    return selected,RequiredContext.from_host(exact)
