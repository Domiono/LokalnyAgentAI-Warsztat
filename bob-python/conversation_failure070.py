"""Known local text-engine failure + unbound discourse boundary. No tool dispatch."""
import re,json,urllib.error,http.client
from natural_chat import fold,writing_followup
import followup

class TextEngineUnavailable(ValueError):
    """Actual known engine capability/transport/startup failure."""
class TextResponseInvalid(ValueError):
    """The local model replied but its text response cannot be validated."""

ABSENT="Nie mam teraz dostępnego modelu tekstowego. Nie wygenerowałem odpowiedzi. Włącz model rozmowy i wyślij to pytanie ponownie."
UNAVAILABLE="Lokalny model tekstowy jest niedostępny lub nie odpowiedział. Nie wygenerowałem odpowiedzi. Sprawdź model rozmowy i spróbuj ponownie."
INVALID="Lokalny model nie zwrócił potwierdzonej odpowiedzi tekstowej. Nie będę zgadywać jej treści. Spróbuj ponownie lub skróć polecenie."
ORPHAN="Poprzednie zadanie nie ma zapisanej odpowiedzi. Nie potwierdzam jego wykonania."
UNBOUND="Nie mam potwierdzonej odpowiedzi, do której mogę się odnieść. Podaj wprost temat lub tekst, który mam sprawdzić. Nie szukam go w internecie na podstawie domysłu."

def request_local(call,*args,**kwargs):
    # Only the actual LocalModel request to its configured localhost endpoint
    # uses this adapter. No broad catch around chat, project or DB operations.
    try:return call(*args,**kwargs)
    except urllib.error.HTTPError as err:
        if err.code in (400,422):
            raise TextResponseInvalid(INVALID) from err
        raise TextEngineUnavailable(UNAVAILABLE) from err
    except (urllib.error.URLError,ConnectionError,TimeoutError,http.client.HTTPException) as err:
        raise TextEngineUnavailable(UNAVAILABLE) from err
    except (json.JSONDecodeError,UnicodeDecodeError) as err:
        raise TextResponseInvalid(INVALID) from err
    except ValueError as err:
        # request_json has a single explicit response-size cap. Other program
        # ValueErrors are not automatically treated as an engine outage.
        if str(err)=="Odpowiedź przekracza limit.":raise TextResponseInvalid(INVALID) from err
        from structured_context066 import LIMIT,COUNT,INCOMPLETE
        if str(err) in (LIMIT,COUNT,INCOMPLETE):raise TextResponseInvalid(str(err)) from err
        raise

def choice(response):
    if not isinstance(response,dict):raise TextResponseInvalid(INVALID)
    rows=response.get("choices")
    if not isinstance(rows,list) or not rows or not isinstance(rows[0],dict):raise TextResponseInvalid(INVALID)
    row=rows[0];message=row.get("message")
    if not isinstance(message,dict) or not isinstance(message.get("content"),str):raise TextResponseInvalid(INVALID)
    return row,message

def final_text(reply):
    if not isinstance(reply,dict) or not isinstance(reply.get("content"),str):raise TextResponseInvalid(INVALID)
    try:value=json.loads(reply["content"])
    except (json.JSONDecodeError,UnicodeDecodeError) as err:raise TextResponseInvalid(INVALID) from err
    if not isinstance(value,dict) or value.get("name")!="final" or not isinstance(value.get("arguments"),dict) or not isinstance(value["arguments"].get("text"),str) or not value["arguments"]["text"].strip():raise TextResponseInvalid(INVALID)
    text=value["arguments"]["text"]
    try:
        if len(text)>8000 or len(text.encode("utf-8","strict"))>32000:raise TextResponseInvalid(INVALID)
    except UnicodeEncodeError as err:raise TextResponseInvalid(INVALID) from err
    return text

# Grammatical references, not a catalog of tasks. Apply only at a known
# interrupted/unanswered boundary, never on a valid completed conversation.
# Deictic pronouns/adjectives whose referent is not provided in this turn.
_DEICTIC=re.compile(r"\b(?:tego|tej|tych|temu|tym|tamt(?:o|a|e|en|ego|ej|ych|emu|ym)|tak(?:iego|iej|ich|iemu)|poprzedni(?:ego|ej|ch|a|e|y|m|emu))\b")
_BARE=re.compile(r"\b(?:to|ten|ta|te|tam)\b")
# "Co to jest Python?" introduces its own subject; unlike "Co to znaczy?"
# or a bare demonstrative, the grammatical expletive does not refer back.
_EXPLETIVE=re.compile(r"\bco to (?:jest|sa)\s+(?=[a-z0-9])")
# Discourse lead-in "to/teraz" does not name a missing referent.
_LEAD=re.compile(r"^(?:(?:a|no|to|wiec|teraz|prosze)[ ,]+){1,5}(?=\S)")

def unresolved_reference(text):
    if not isinstance(text,str) or not text.strip():return False
    from unfulfilled_goal073 import continuation
    if continuation(text):return True
    known_follow,_=followup.request(text)
    if known_follow=="resume_patch":return False # independently verified saved proposal route
    if known_follow is not None or writing_followup(text,{"kind":"writing"}):return True
    t=" ".join(fold(text).split())
    # Explicit quoted phrases are literal data; do not bind them as discourse
    # references. Unmatched quotes remain subject to ordinary route policy.
    t=re.sub(r'["„“«][^"”»\n]{1,120}["”»]'," jawny_temat ",t)
    t=_EXPLETIVE.sub("co jest ",t)
    t=_LEAD.sub("",t,count=1)
    if _DEICTIC.search(t) or _BARE.search(t):return True
    # Possessive references in an otherwise unbound public query, except
    # an explicit local antecedent linked within the same noun phrase.
    import research
    candidate=research.explicit_read_query(text) or research.query(text)
    if candidate and re.search(r"\b(?:jego|jej|ich|nim|niej|nich)\b",fold(candidate)) and not re.search(r"\b[a-z0-9]+\s+i\s+(?:jego|jej|ich)\b",fold(candidate)):return True
    # Explicit request to search/read without a subject used to borrow the
    # previous *older* question after the interrupted pair was removed.
    import web_search,public_web
    q=web_search.query_from_text(text)
    if q is not None and not q.strip():return True
    if public_web.wants_web(text)=="read" and q is None and not public_web.domain(text):return True
    return False

def boundary(chat):
    row=chat.db.execute("SELECT role,context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
    if not row:return None
    if row[0]=="user":return "orphan"
    anchor=chat.last_anchor()
    return "interrupted" if isinstance(anchor,dict) and anchor.get("kind")=="interrupted_generation" else None


def orphan_preceding_anchor(chat):
    """The immediately preceding visible assistant anchor, never an older match."""
    rows=chat.db.execute("SELECT m.role,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT 2").fetchall()
    if len(rows)!=2 or rows[0][0]!="user" or rows[0][1] or rows[1][0]!="assistant" or rows[1][1] or not isinstance(rows[1][2],str):return None
    try:
        a=json.loads(rows[1][2]);return a if isinstance(a,dict) else None
    except (ValueError,TypeError,RecursionError):return None


def recover_verified_orphan(chat,text,progress=None):
    """Give existing exact durable recovery precedence over a chat-only orphan.

    This is not a route classifier or replay: each owner independently proves
    the still-latest unanswered request and current project against its own
    journal. Ambiguous owners or any private/unbound input stay held. Only
    explicit local recovery/status routines are eligible, never model/public tools.
    """
    from personal_memory import sensitive
    from project_read import scrub
    if boundary(chat)!="orphan" or sensitive(text) or scrub(text)!=text:return None
    import artifact_receipt068 as receipt, derived_goal068 as derived, wav_trim_follow068 as wav, goal_flow068 as goals
    choices=[]
    for module,store_key in ((wav,receipt.WAV_KEY),(derived,None)):
        if module.recovery_action(text) is None:continue
        try:
            store=receipt.ChatStore(chat,store_key) if store_key is not None else receipt.ChatStore(chat)
            row=receipt.load(store)
            if module.active(chat,None,row) is not None:choices.append((module,None))
        except (ValueError,OSError,TypeError,KeyError,AttributeError,RecursionError):pass
    action=goals.explicit_recovery_action(text)
    if action is not None:
        scope=goals.stored_scope(chat)
        if goals.orphaned_checkpoint_row(chat,scope) is not None:choices.append((goals,scope))
    if len(choices)!=1:return None
    owner,scope=choices[0]
    if owner is wav:return wav.recover(chat,text,None)
    if owner is derived:return derived.handle(chat,text,None,progress)
    if action=="status":return goals.orphaned_checkpoint_status(chat,text,scope)
    if action=="resume":return goals.resume_existing(chat,text,progress)
    # The existing explicit discard command only discards the local journal.
    return goals.request(chat,text,None,progress) if action=="discard" else None
