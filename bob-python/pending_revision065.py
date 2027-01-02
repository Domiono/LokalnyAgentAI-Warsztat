"""Refine one existing pending code proposal without discarding it on failure."""
import re,ast
from natural_chat import fold
from function_probe059 import fresh,safe
from project_audit052 import read_bytes
from agent import digest
from gdscript_guard049 import issue
from model_profiles import preview_mode
from project_read import scrub
BAD="Nie zmieniłem poprzedniej propozycji. Wybierz jedną zwykłą poprawkę istniejącego pliku Python lub GDScript."
HOLD="Nie potwierdziłem nowej wersji. Poprzednia poprawka nadal czeka na decyzję."
STALE="Plik lub propozycja zmieniły się podczas przygotowania nowej wersji. Nie zastąpiłem poprawki."
Q=r'[„`]([^”`\r\n]{1,250})[”`]'
def request(text):
    if not isinstance(text,str) or len(text)>1200:return None
    t=text.strip()
    m=re.fullmatch(r"(?iu)(?:zmień|zmien|zamień|zamien) w (?:tej )?propozycji "+Q+r" na "+Q+r"[.!?]?",t)
    if m:return ("exact",m.groups())
    m=re.fullmatch(r"(?iu)(?:dopracuj|popraw|zmień|zmien) (?:tę|te|oczekującą|oczekujaca|aktualną|aktualna) (?:poprawkę|poprawke|propozycję|propozycje):\s*(.{3,900})",t)
    if m:return ("model",m[1])
    return None
def candidate(current,mode,value,model,path):
    if len(current)>8000:raise ValueError(HOLD)
    if mode=="exact":
        a,b=value
        at=current.find(a)
        if a==b or at<0 or current.find(a,at+1)>=0 or scrub(a)!=a or scrub(b)!=b:raise ValueError(HOLD)
        return current.replace(a,b,1)
    if not getattr(model,"edit_file",None):raise ValueError(HOLD)
    return model.edit_file(path,current,"Dopracuj istniejącą propozycję: "+value+". Zachowaj wszystkie wcześniejsze poprawki, poza tymi, które użytkownik polecił zmienić. Nie zmieniaj innych plików.",[], "")
def run(chat,cmd):
    w=chat.s.w
    if len(w.pending)!=1 or w.groups:return chat.result(BAD)
    old_id,draft=next(iter(w.pending.items()))
    from patch_draft import EXACT_KEY,EXACT_FLAG,exact_pending
    if not safe(draft.get("path")) or draft.get("old") is None or set(draft)-{"path","old","text","exact_old",EXACT_FLAG}:return chat.result(BAD)
    saved=chat.drafts.load()
    was_exact=EXACT_FLAG in draft or bool(saved and saved[0].get("proposal")==old_id and EXACT_KEY in saved[0])
    if was_exact and not (saved and saved[0].get("proposal")==old_id and EXACT_KEY in saved[0] and exact_pending(saved[0],draft)):return chat.result(STALE)
    path=draft["path"];manager=chat.s.agent.model;mode,value=cmd
    try:
        if not fresh(w,draft):return chat.result(STALE)
        source=read_bytes(w,path);project=chat.project_key();current=draft["text"]
        if mode=="model" and preview_mode():
            if not getattr(manager,"managed_coder",False):return chat.result(HOLD)
            with manager.coding() as coder:nexttext=candidate(current,mode,value,coder,path)
        else:nexttext=candidate(current,mode,value,manager,path)
        if not isinstance(nexttext,str) or not nexttext.strip() or nexttext.rstrip()==current.rstrip() or len(nexttext.encode("utf-8"))>80000:return chat.result(HOLD)
        if path.lower().endswith(".gd") and issue(nexttext):return chat.result(HOLD)
        if path.lower().endswith(".py"):ast.parse(nexttext)
        if (chat.project_key()!=project or len(w.pending)!=1 or w.pending.get(old_id) is not draft or draft["text"]!=current or w.groups or not fresh(w,draft) or read_bytes(w,path)!=source):return chat.result(STALE)
        result=w.propose(path,nexttext,expected=draft["old"]);new_id=result["proposal"]
        if new_id==old_id:return chat.result(HOLD)
        try:
            if not fresh(w,draft) or read_bytes(w,path)!=source:raise RuntimeError(STALE)
            w.pending[new_id]["exact_old"]=digest(source.decode("utf-8"))
        except (RuntimeError,ValueError,OSError,UnicodeError):
            w.pending.pop(new_id,None);return chat.result(STALE)
        if was_exact and chat.drafts.load()!=saved:
            w.pending.pop(new_id,None);return chat.result(STALE)
        del w.pending[old_id]
        anchor=chat.exact_proposal_anchor(result,replacing=old_id) if was_exact else chat.diagnosis_anchor(result)
        if was_exact and anchor is None:
            w.pending.pop(new_id,None);w.pending[old_id]=draft
            return chat.result(STALE)
        return chat.result("Przygotowałem nową wersję poprawki w "+path+". Zastąpiłem tylko propozycję, nie plik. Przejrzyj ją ponownie i sprawdź testy przed zapisem. Nie uruchomiłem kodu.",anchor=anchor)
    except (ValueError,OSError,TypeError,SyntaxError,KeyError,UnicodeError,ArithmeticError,RuntimeError):return chat.result(HOLD)
