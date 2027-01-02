"""Natural task progress from current local state and confirmed result context."""
from natural_chat import fold
from pending_control066 import snapshot,report,anchor as pending_anchor
import result_scope065 as scope
import model_context_metrics066 as model
import readonly_follow065 as follow
import measurement_follow067 as measurements
import text_workshop065 as writing
IDLE="Nie mam bieżącego zadania wykonywanego w tle w tej aplikacji."
NO_EVIDENCE="Nie mam też potwierdzonego wyniku ostatniej pracy. Podaj zadanie, którym mam się zająć."
WAIT="Nie uruchamiam kolejnych działań bez Twojego polecenia."
REQUESTS={"jak idzie","jak idzie praca","jak idzie zadanie","i jak","i jak idzie","i jak postepy","jak postepy","jakie postepy","na czym stoimy","na jakim etapie jestes","co juz zrobiles","co do tej pory zrobiles","pracujesz","czy pracujesz","czy jeszcze pracujesz","status","jaki status"}
def request(text):
    return isinstance(text,str) and len(text)<=160 and " ".join(fold(text).split()).rstrip(" .!?") in REQUESTS

def active_snapshot(chat):
    try:return snapshot(chat)
    except (ValueError,TypeError,KeyError,OSError):return None

def keep_read(chat,a):
    # A status question must not replace the original typed local measurement.
    kept=dict(a)
    m=measurements.previous(chat,a)
    if m:kept.update(m)
    elif not kept.get("readonly_follow065"):
        rows=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 2").fetchall()
        if len(rows)==2 and rows[0][0]=="assistant" and rows[1][0]=="user" and not rows[0][2] and not rows[1][2] and follow.parse(rows[1][1]):
            kept["readonly_follow065"]=rows[1][1]
    return kept

def context(chat,a):
    if not isinstance(a,dict):a={}
    kind=a.get("kind")
    if kind=="project_read" and a.get("project")==chat.project_key():
        if a.get("file_health_choice067") is True:return "Czekam na wybór jednego pliku z poprzednio pokazanej listy. Nie odczytałem jeszcze jego treści.",a
        if a.get("plan_step067") is True and isinstance(a.get("reports"),list) and 2<=len(a["reports"])<=6:
            return f"W rozmowie zapisano wyniki {len(a['reports'])} kroków lokalnego planu; sprawdź każdy osobny wynik. Mogę powtórzyć wskazany krok.",a
        return "Ostatni wynik lokalnego narzędzia jest zapisany w rozmowie. Nie powtarzam odczytu bez polecenia ani nie zakładam, że cały plik działa.",keep_read(chat,a)
    if kind in ("creative_choice066","artifact_intent065"):
        return "Czekam na Twój wybór zakresu poprzedniego zadania. Nie uruchamiam go przed wyborem.",a
    if kind=="material":
        return "Ostatni wynik materiału PBR jest w rozmowie. Nie potwierdzam teraz integralności map; możesz poprosić o sprawdzenie zapisanych map.",a
    if kind=="calc065":
        return "Ostatnie obliczenie jest w rozmowie. Możesz kontynuować działania na jego wyniku.",a
    if kind in ("writing","text_repair065"):
        draft=writing.source(chat,a)
        if draft:return "Ostatni tekst jest zachowany. Możesz kontynuować redakcję lub wrócić do ostatniego tekstu.",writing.repair_anchor(*draft)
    archive=model.previous(chat,a)
    if archive:
        answer,kept=scope.evaluate(chat,a,archive[0])
        if "Potwierdzone teraz: archiwum" in answer:
            # Keep original recipe identity as well as validated exact archive
            # pointer; do not copy binary content into another message.
            return answer,{**a,"status_model_source067":archive[1]["source"],"status_model_sha067":archive[1]["sha"]} if kind in model.KINDS else archive[1]
        return answer,kept
    if kind in ("patch","local_app064","research","web","grounded","search","history_search","local_blender","local_blender_pbr","local_model","everyday059"):
        return scope.evaluate(chat,a,None)
    return NO_EVIDENCE,None

def preserve_unmet_idle(chat,text):
    """Known status-only request, current exact no-output root; no peer effects."""
    if not request(text):return None
    import unfulfilled_goal073 as unmet
    if not unmet.safe(text):return None
    from unmet_choice075 import _peer_clear
    try:
        prior=unmet.verified_goal(unmet.rows(chat),chat.project_key())
        if prior is None or prior[3]!=unmet.NEEDS or prior[2]>=4 or not _peer_clear(chat):return None
        # Reject all current process-owned review/draft contexts, even those
        # not represented by the ordinary pending patch snapshot.
        from browser_review_gui071 import ReviewSession
        browser=chat.s.browser066
        if isinstance(browser,ReviewSession) and any(x is not None for x in (browser.pending,browser.held_offer,browser.held_follow,browser.held_typed)):return None
        geo=getattr(chat.s,'_geometry070_review',None)
        if geo is not None and any(x is not None for x in (geo.draft,geo.review,geo.ticket)):return None
        import saved_spatial_gui076
        saved=saved_spatial_gui076.get(chat.s)
        if saved is not None and any(x is not None for x in (saved.pending,saved.preview,getattr(saved,'erase_choice',None))):return None
        if getattr(getattr(chat.s,'_docx076_review',None),'active',None) is not None or getattr(getattr(chat.s,'_pending_revision076',None),'active',None) is not None:return None
        state=active_snapshot(chat)
        if state is None or any(state):return None
    except (ValueError,TypeError,KeyError,OSError,AttributeError):return None
    goal,root,depth,_=prior
    chat.add("user",text)
    return chat.result(unmet.status_response(goal),anchor=unmet.mark(chat.project_key(),text,root,depth+1,unmet.STATUS))

def handle(chat,text,a):
    state=active_snapshot(chat)
    if state is None:
        chat.add("user",text);return chat.result("Nie potwierdziłem stanu zadań. Nie uruchamiam żadnego nowego działania.")
    entries,running,dormant=state
    if running and chat.s.repo is not None:
        # Existing read-only poll/recovery for an already-known run only;
        # never starts another remote job.
        chat.add("user",text);return chat.poll(explicit=True)
    answer,kept=context(chat,a)
    if answer==scope.UNKNOWN:answer,kept=NO_EVIDENCE,None
    chat.add("user",text)
    if entries or running or dormant:
        # For pending drafts preserve exact active evidence, so a later
        # cancellation/explanation remains scoped.
        return chat.result(report(entries,running,dormant)+"\n"+(answer if kept else WAIT),anchor={**(kept or pending_anchor(entries,running,dormant)),"status_only067":True})
    return chat.result(IDLE+"\n"+answer,anchor={**kept,"status_only067":True} if kept else None)
