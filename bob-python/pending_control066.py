"""Natural control of local *uncommitted* proposals. Never approves, writes
project files, cancels running remote jobs or silently discards unrelated drafts."""
import re,hashlib,json
from natural_chat import fold
from project_audit052 import safe_label
STATUS="Stan oczekujących zadań:"
NONE="Nie ma potwierdzonej bieżącej propozycji do odrzucenia. Niczego nie zmieniłem."
HOLD="Na razie niczego nie zapisuję ani nie uruchamiam. Oczekujące propozycje pozostają dostępne."
UNCLEAR="Nie potwierdziłem, której propozycji dotyczy „to”. Napisz „Co czeka na zatwierdzenie?”, a potem wskaż poprawkę, grupę albo zadanie GitHub."
RUN="Zadanie GitHub już trwa lub jest odzyskiwane. Nie anulowałem go na GitHubie i nie uruchomiłem duplikatu."
def request(text):
    if not isinstance(text,str) or len(text)>160:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    if t in ("co czeka na zatwierdzenie","co teraz czeka na zatwierdzenie","co mam zatwierdzic","czy cos czeka na zatwierdzenie","czy czekasz na moja zgode","na co teraz czekasz","pokaz oczekujace propozycje"):return "status"
    if t in ("nie teraz","na razie nie","nie rob tego","nie zapisuj","nie zapisuj jeszcze","wstrzymaj sie","wstrzymaj te zmiane","zostaw jak jest","na razie nic nie rob"):return "hold"
    if re.fullmatch(r"(?:anuluj|odrzuc|zrezygnuj z) (?:to|tego|to zadanie|te zadanie|te propozycje)",t):return "this"
    if re.fullmatch(r"(?:anuluj|odrzuc) (?:te |ta |oczekujaca |ostatnia )?(?:poprawke|zmiane|propozycje poprawki)",t):return "patch"
    if re.fullmatch(r"(?:anuluj|odrzuc) (?:te |ta |oczekujaca )?grupe (?:poprawek|zmian)",t):return "group"
    if re.fullmatch(r"(?:anuluj|odrzuc) (?:te |ta |oczekujace )?cofniecie(?: poprawki)?",t):return "undo"
    if re.fullmatch(r"(?:anuluj|odrzuc) (?:te |ta |oczekujace )?(?:zadanie|operacje|propozycje|uruchomienie generatora)(?: na)? (?:github|githubie|zdalne|zdalna)",t):return "remote"
    if t in ("anuluj zadanie github","anuluj zadanie zdalne","odrzuc operacje github","odrzuc propozycje github"):return "remote"
    return None
def digest(value):return hashlib.sha256(json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()).hexdigest()
def snapshot(chat):
    entries=[];project=chat.project_key()
    for key,p in chat.s.w.pending.items():
        typ="undo" if p.get("undo") else "patch"
        entries.append((typ,key,digest([project,key,p["path"],p.get("old"),p["text"],p.get("undo")]),("Cofnięcie: " if typ=="undo" else "Poprawka: ")+safe_label(p["path"])))
    for key,rows in chat.s.w.groups.items():
        entries.append(("group",key,digest([project,key,[(p["path"],p["text"],p["new_text"]) for p in rows]]),"Grupa poprawek: "+str(len(rows))+" plików"))
    repo=chat.s.repo;flow=chat.flow;running=bool(flow and flow.get("run_id"))
    if repo is not None:
        running=running or bool(repo.journal.dispatch_pending(repo.key)) or bool(chat.db.execute("SELECT 1 FROM chat_runs WHERE repo=?",(repo.key,)).fetchone())
        if flow and flow.get("repo")==repo.key and not running:
            key=flow.get("plan_id");p=repo.plans.get(key)
            if p is not None and p.kind in ("file","dispatch"):
                entries.append(("remote",key,digest([repo.key,key,p.kind,p.details]),"GitHub: "+("oczekujące uruchomienie generatora; wcześniejszy zapis recepty nie zostanie cofnięty" if p.kind=="dispatch" else "oczekujący zapis recepty")))
    # Local-only saved stale draft is informational, never directly restored or cancelled here.
    saved=chat.drafts.load()
    dormant=bool(saved and saved[0].get("project")==project and saved[0].get("proposal") not in chat.s.w.pending)
    return entries,running,dormant
def anchor(entries,running,dormant):
    return {"kind":"pending_control066","snapshot066":digest([(t,k,h) for t,k,h,_ in entries]+[running,dormant])}
def report(entries,running,dormant):
    lines=[STATUS]
    lines.extend("• "+label for _,_,_,label in entries[:12])
    if len(entries)>12:lines.append("• Dodatkowe propozycje: "+str(len(entries)-12))
    if running:lines.append("• GitHub: zadanie uruchomione albo w trakcie odzyskiwania; nie potwierdzam jego zakończenia.")
    if dormant:lines.append("• Zapisana lokalna wersja robocza: możesz najpierw ją wznowić.")
    if not entries and not running and not dormant:lines.append("Nie ma bieżących oczekujących propozycji.")
    lines.append("Samo sprawdzenie stanu niczego nie zapisuje ani nie uruchamia.")
    return "\n".join(lines)
def contextual_patch(chat,a,row):
    if not isinstance(a,dict) or a.get("kind")!="patch" or a.get("project")!=chat.project_key() or row[0]!="patch" or a.get("proposal")!=row[1]:return False
    p=chat.s.w.pending.get(row[1])
    return bool(p and p["path"]==a.get("path") and p["old"]==a.get("old") and hashlib.sha256(p["text"].encode()).hexdigest()==a.get("new"))
def handle(chat,text,cmd,a):
    rows,running,dormant=snapshot(chat);before_anchor=anchor(rows,running,dormant)
    chat.add("user",text)
    if cmd=="status":return chat.result(report(rows,running,dormant),anchor=before_anchor)
    if cmd=="hold":return chat.result(HOLD+("\n"+RUN if running else "")+"\n"+report(rows,running,dormant),anchor=before_anchor)
    # Explicit rejection of the sole current-project durable exact draft
    # need not read or restore stale bytes. Never infer "this" or remove peers.
    from patch_draft import EXACT_KEY
    saved=chat.drafts.load()
    if dormant and saved and EXACT_KEY in saved[0] and saved[0].get("project")==chat.project_key() and cmd in ("patch","this"):
        if cmd!="patch" or rows or running:return chat.result(UNCLEAR,anchor=before_anchor)
        if snapshot(chat)!=(rows,running,dormant) or chat.drafts.load()!=saved:return chat.result(UNCLEAR,anchor=before_anchor)
        with chat.db:chat.drafts.forget(saved[0]["proposal"])
        if chat.drafts.load() is not None:return chat.result("Nie potwierdziłem odrzucenia zapisanej wersji.")
        return chat.result("Odrzuciłem zapisaną wersję roboczą poprawki. Nie zapisano żadnych plików.")
    if cmd=="this":
        picks=[row for row in rows if contextual_patch(chat,a,row)]
        if not picks and isinstance(a,dict) and a==before_anchor and len(rows)==1 and not running and not dormant:picks=rows
        if not picks:return chat.result(UNCLEAR,anchor=before_anchor)
    else:picks=[row for row in rows if row[0]==cmd]
    if len(picks)!=1:
        return chat.result(RUN if cmd=="remote" and running else UNCLEAR if len(picks)>1 else NONE,anchor=before_anchor)
    typ,key,_,label=picks[0]
    # Revalidate exact in-memory state before dropping a proposal; no project writes.
    if snapshot(chat)!=(rows,running,dormant):return chat.result(UNCLEAR)
    if typ=="remote":
        result=chat.s.action("gh_discard",{"id":key})
        if not result.get("discarded") or key in chat.s.repo.plans:return chat.result("Nie potwierdziłem odrzucenia zadania.")
        return chat.result("Odrzuciłem tylko oczekującą operację GitHub. Nie uruchomiłem jej. Nie cofnięto wcześniejszego zapisu recepty ani gałęzi.")
    chat.s.action("discard",{"id":key})
    if key in chat.s.w.pending or key in chat.s.w.groups:return chat.result("Nie potwierdziłem odrzucenia propozycji.")
    return chat.result("Odrzuciłem oczekującą propozycję: "+label+". Nie zapisano żadnych plików.")
