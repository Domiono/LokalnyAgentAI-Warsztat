"""Explicit fresh verification of the same completed local goal, not historical replay."""
from natural_chat import fold
from goal_contract068 import canonical
import goal_runner068 as lifecycle
HOLD="Nie potwierdziłem świeżej kontroli dokładnie tego samego zakończonego celu. Poprzedni raport pozostaje historyczny; nie przedstawiam go jako aktualnego."
REQUESTS={
    "sprawdz ponownie ten wynik","sprawdz jeszcze raz ten wynik","zweryfikuj jeszcze raz ten wynik",
    "ten wynik jest nieaktualny sprawdz ponownie","wynik jest nieaktualny sprawdz ponownie",
    "ten wynik sie nie zgadza sprawdz ponownie","wynik sie nie zgadza sprawdz jeszcze raz",
    "sprawdz ponownie ten plan","powtorz odczyty tego planu","odczytaj te pliki jeszcze raz",
}
def request(text):
    if not isinstance(text,str) or len(text)>160:return False
    return " ".join(fold(text).replace(","," ").split()).rstrip(" .!?") in REQUESTS
class Temporary:
    def __init__(self):self.raw=None
    def load(self):return self.raw
    def save(self,raw):self.raw=raw
    def clear(self):self.raw=None
def comparison(steps,old,new,labels):
    changed=[i for i,(before,after) in enumerate(zip(old,new),1) if before!=after]
    text=f"Świeża kontrola: {len(steps)}/{len(steps)} potwierdzonych odczytów. Różne raporty: {len(changed)}, bez różnicy w mierzonym wyniku: {len(steps)-len(changed)}."
    for i,(step,report) in enumerate(zip(steps,new),1):
        text+=f"\n{i}. {step.path} — {labels[step.kind]} [{'wynik różny' if i in changed else 'wynik bez różnicy'}]:\n{report}"
    return text+"\nPorównałem wyłącznie wyniki kolejnych odczytów z poprzednim raportem, nie całą zawartość plików ani przyczynę zmiany. Poprzedni raport dotyczy czasu poprzedniego odczytu. Nie zmieniłem plików."
def fresh(chat,a,progress):
    import goal_flow068 as g
    if not isinstance(a,dict) or a.get("phase068")!="done":return chat.result(HOLD)
    try:
        # Exact last completed scope; no current-filename search or unsafe override.
        scope=g.stored_scope(chat);prior=g.saved_evidence(chat,a)
        if not prior:return chat.result(HOLD)
        steps,old=prior
        if not steps or len(steps)!=len(old):return chat.result(HOLD)
        source=scope["source068"];plan=g.typed_plan(chat,source,steps)
        raw=g.ChatStore(chat).load()
        sr=chat.db.execute("SELECT value FROM chat_options WHERE name=?",(g.SCOPE_KEY,)).fetchone()
        if sr is None:return chat.result(HOLD)
        raw_scope=sr[0]
        for step in steps:g.safe_path(chat.s.w.root,step.path)
        if g.stored_scope(chat)!=scope or g.ChatStore(chat).load()!=raw or g.saved_evidence(chat,a)!=prior:return chat.result(HOLD)
        # Reuse the same verified adapter and local lifecycle. Old checkpoint
        # remains authoritative historical evidence until all new steps verify.
        return g.execute(chat,source,steps,{},progress,refresh=(a,scope,raw,raw_scope,old))
    except (ValueError,OSError,TypeError,KeyError,AttributeError,RecursionError):return chat.result(HOLD,anchor=a)
