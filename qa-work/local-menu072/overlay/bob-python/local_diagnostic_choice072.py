"""Ephemeral explicit local diagnostic tool from the existing universal chat menu.
No inferred intent or read before user selection. Uses existing authenticated State action.
"""
import secrets,time
import goal_contract068 as contract,turn_frame_gui070 as frame
from coding_workflow068 import sha
ACTION="local_diagnostic_choose072"
LABEL="Sprawdź połączenia funkcji Python"
NOTE="Narzędzie lokalne (nie wymaga modelu): sprawdza proste wywołania funkcji Python w 3–8 widocznych plikach jednego folderu. Tylko odczyt, bez internetu, uruchamiania kodu i zapisu."
HOLD="Zakres wyboru zmienił się. Nie potwierdziłem wyniku ani nie zmieniłem projektu."
INCONCLUSIVE="Nie potwierdziłem wyniku kontroli prostych wywołań w obsługiwanym zakresie. Nie uruchomiłem kodu ani nie zmieniłem projektu."
def scope(chat):
    w=chat.s.w
    if w.pending or w.groups or not w.root.is_dir() or frame.review_pending(chat) or frame.pending_turn(chat):return None
    if getattr(chat,"flow",None) and (chat.flow.get("run_id") or chat.flow.get("plan_id")):return None
    # Retained/read-owning state is not disturbed by this optional local action.
    if chat.db.execute("SELECT 1 FROM chat_options WHERE name IN ('public_capture_scope070_HOLD','local_goal_pilot_active070_HOLD','conversation_frame070_HOLD') LIMIT 1").fetchone():return None
    for key in ("_program_pilot070","_read_pilot070"):
        if getattr(getattr(chat,key,None),"pending",None):return None
    rows=list(chat.db.execute("SELECT id,role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 2"))
    if rows and rows[0][1]!="assistant":return None
    return (id(w),chat.project_key(),chat.pilot_owner_epoch070,chat.browser_epoch068,contract.digest([rows,chat.last_anchor()]),frame.owners(chat))
def offer(chat):
    try:
        revoke(chat)
        current=scope(chat)
        if current is None:return None
        token=secrets.token_urlsafe(24);chat._diagnostic_choice072=(token,current,time.monotonic()+180)
        return {"token":token,"label":LABEL,"note":NOTE,"project":chat.s.w.root.name,"actions":["inspect","cancel"]}
    except (ValueError,OSError,TypeError,KeyError):return None
def revoke(chat):
    if hasattr(chat,"_diagnostic_choice072"):del chat._diagnostic_choice072
def action(state,name,data):
    if name!=ACTION or not isinstance(data,dict) or set(data)!={"token","choice","confirmation"} or data["confirmation"] is not True or data["choice"] not in ("inspect","cancel") or type(data["token"]) is not str:raise ValueError(HOLD)
    chat=state.chat;old=getattr(chat,"_diagnostic_choice072",None)
    if old is None or not secrets.compare_digest(data["token"],old[0]):raise ValueError(HOLD)
    if time.monotonic()>old[2] or scope(chat)!=old[1]:
        revoke(chat);raise ValueError(HOLD)
    revoke(chat)
    if data["choice"]=="cancel":return {"history":chat.history(),"diagnostic_choice_dismissed072":True}
    import python_call_host072 as host
    w=state.w;project=chat.project_key();plan=contract.build(sha(LABEL),project,[{"id":"inspect","tool":"coding_dependency_graph","args":{"candidate":False},"effect":"local_read"}],network="none",max_steps=1)
    from turn_ceiling071 import scope as ceiling,Mode
    try:
        with ceiling(Mode.LOCAL_ONLY):
            r=host.scan(chat,LABEL,False,w.list_inventory(),whole=True)
    except (RuntimeError,ValueError,OSError,TypeError):raise ValueError(HOLD) from None
    if scope(chat)!=old[1] or state.w is not w:raise ValueError(HOLD)
    answer=r[0] if r else INCONCLUSIVE
    ev={"candidate":False,"source_count":len(r[-1]),"inventory_sha":r[-2]} if r else {"candidate":False,"limited":True}
    contract.step_result(plan["steps"][0],"verified" if r else "inconclusive",ev,answer)
    chat.add("user",LABEL+" (tylko odczyt wybranego projektu).")
    return chat.result(answer,anchor={"kind":"project_read","project":project,"plan_sha":plan["plan_sha"]})
