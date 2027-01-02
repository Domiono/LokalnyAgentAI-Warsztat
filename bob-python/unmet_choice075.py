"""One-use visible host selection of an exact no-output referent. No tool authority."""
import hmac,json,secrets,re
from goal_contract068 import digest
import unfulfilled_goal073 as frame
HOLD="Ten wybór nie jest już aktualny. Sprawdź najnowszą wiadomość."
def _context(chat):
    return frame.verified_context(frame.rows(chat),chat.project_key())
def _peer_clear(chat):
    import turn_frame_gui070 as owner
    if chat.flow is not None or chat.s.w.pending or chat.s.w.groups or chat.db.execute("SELECT 1 FROM chat_runs LIMIT 1").fetchone():return False
    if chat.db.execute("SELECT 1 FROM chat_options WHERE name IN ('public_capture_scope070_HOLD','local_goal_pilot_active070_HOLD','conversation_frame070_HOLD') LIMIT 1").fetchone():return False
    read=getattr(chat,"_read_pilot070",None);program=getattr(chat,"_program_pilot070",None)
    if getattr(read,"pending",None) or getattr(program,"pending",None) or owner.review_pending(chat) or owner.pending_turn(chat):return False
    return True
def _current(chat):
    if not _peer_clear(chat):return None
    c=_context(chat)
    if c is None or c["state"]!=frame.CHOICE or c["last_action"] is not None:return None
    rows=chat.db.execute("SELECT m.id,m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id DESC LIMIT ?",(2*(c["depth"]+1),)).fetchall()
    if not rows or rows[0][1]!="assistant" or not rows[0][4]:return None
    import turn_frame_gui070
    scope=digest([chat.project_key(),chat.browser_epoch068,chat.pilot_owner_epoch070,turn_frame_gui070.owners(chat),rows])
    return c,rows[0][0],rows[0][4],scope
def view(chat):
    c=_context(chat)
    if c is None:return None
    if c["state"]==frame.DISCARDED:return {"state":"discarded","notice":frame.DISCARDED_NOTICE}
    if c["state"]!=frame.CHOICE:
        if c["confirmed"]:return {"state":"selected","notice":frame.SELECTED_NOTICE,"goal":c["goal"],"confirmed":c["confirmed"]}
        return None
    try:cur=_current(chat)
    except (ValueError,TypeError,AttributeError,OSError):
        chat._unmet_offer075=None;return None
    if cur is None:
        chat._unmet_offer075=None;return None
    _,_,_,scope=cur
    cached=getattr(chat,"_unmet_offer075",None)
    if not cached or cached[0]!=scope:
        cached=(scope,secrets.token_urlsafe(24));chat._unmet_offer075=cached
    return {"state":"choice","goal":c["goal"],"current":c["current"],"token":cached[1],"epoch":chat.browser_epoch068}
def choose(chat,data):
    if type(data) is not dict or set(data)!={"token","choice","confirmation","draft","turn_epoch068"} or data["confirmation"] is not True or data["draft"]!="" or type(data["token"]) is not str or re.fullmatch(r"[A-Za-z0-9_-]{32}",data["token"]) is None or data["choice"] not in frame.CHOICES or type(data["turn_epoch068"]) is not int:raise ValueError(HOLD)
    if chat.db.in_transaction:raise ValueError(HOLD)
    chat.db.execute("BEGIN IMMEDIATE")
    try:
        try:cur=_current(chat)
        except (ValueError,TypeError,AttributeError,OSError):raise ValueError(HOLD) from None
        cached=getattr(chat,"_unmet_offer075",None)
        if cur is None or cached is None or data["turn_epoch068"]!=chat.browser_epoch068 or cached[0]!=cur[3] or not hmac.compare_digest(cached[1],data["token"]):raise ValueError(HOLD)
        _,mid,old,_=cur;marker=frame.decide(frame.rows(chat),chat.project_key(),data["choice"])
        if marker is None:raise ValueError(HOLD)
        cursor=chat.db.execute("UPDATE chat_anchors SET detail=? WHERE message_id=? AND detail=?",(json.dumps(marker,ensure_ascii=False),mid,old))
        if cursor.rowcount!=1:raise ValueError(HOLD)
        chat.db.commit()
    except Exception:
        chat.db.rollback();raise
    chat._unmet_offer075=None
    chat.browser_epoch068+=1
    return {"history":chat.history(),"choice075":data["choice"],"chat_epoch068":chat.browser_epoch068}

def before_owner_event(chat,name):
    # A peer review can enter and leave without adding a chat row. Retire only
    # the volatile no-effect button before its typed lifecycle event, even if
    # the peer later returns to its former visible state. Never revoke the peer.
    if name.startswith(("pilot070_program_","pilot070_geometry_","pilot070_read_","pilot070_public_","pilot074_health_","turn070_","experience070_")) and not name.endswith(("_status","_progress","_list","_suggest","_offer")):
        chat._unmet_offer075=None
