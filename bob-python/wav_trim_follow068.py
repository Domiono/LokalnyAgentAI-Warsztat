"""Contextual zero-edge WAV copy, using an exact verified prior audio result.

Only whole digital-zero edge frames are removed. Retained PCM bytes, sample
rate and channels are independently checked. No in-place edit, no playback,
noise suppression or claims about a perceived silence.
"""
import re,struct,unicodedata
from pathlib import Path
from natural_chat import fold
from personal_memory import sensitive
from project_read import scrub
from program_adapters import safe_path
from goal_contract068 import build,step_result,valid_result
from measurement_follow067 import source_text
from derived_goal068 import read,absent,publish,digest
import artifact_receipt068 as receipt
import wav_trim057,wav_check055
OFFER="Mogę przyciąć wyłącznie cyfrową ciszę na obu brzegach i utworzyć osobną kopię. Oryginału nie zmienię. Napisz „Tak, zrób kopię”."
HOLD="Nie potwierdziłem jednego lokalnego celu: przycięcie wyłącznie cyfrowej ciszy z początku i końca do osobnej kopii WAV. Nie odczytałem pliku ponownie ani nie rozpocząłem zapisu."
PARTIAL="Poprzedni plan ma niepotwierdzone kroki. Najpierw wznów lub odrzuć go; nie zapisuję kopii z niepełnego zakresu."
STALE="Aktualny pomiar WAV różni się od wcześniejszego wyniku albo plik nie jest dostępny. Ponów sprawdzenie; nie utworzyłem kopii."
UNSUPPORTED="Nie przygotowałem kopii: potrzebny prosty WAV PCM 16-bit z cyfrowymi zerami na początku lub końcu i niezerowymi próbkami wewnątrz. Nie usuwam realnie cichego dźwięku ani wszystkich próbek. Oryginał bez zmian."
COLLISION="Nazwa kopii jest zajęta albo niepotwierdzona. Nie nadpisałem istniejącego pliku."
UNCERTAIN="Nie potwierdziłem trwałego zapisu kopii WAV. Nie ponawiam zapisu. Napisz „Sprawdź zapis kopii WAV” albo „Odrzuć zapis kopii WAV”."
CHOICE="wav_trim_choices068";OFFER_KEY="wav_trim_offer068";MARK="wav_trim_copy068"
NAME=re.compile(r"[A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.wav",re.I)
EDGE=r"(?:(?:z|na) poczatku (?:i|oraz) (?:z |na )?konc(?:a|u)|na brzegach|z obu brzegow)"
TRIM=r"(?:usun|wytnij|przytnij|obetnij) (?:cyfrowa )?cisze "+EDGE
COPY=r"(?:zrob|utworz|przygotuj|zapisz) (?:mi )?(?:(?:osobna|nowa|druga) )?kopie(?: (?:tego )?(?:nagrania|dzwieku|wav))? bez (?:cyfrowej )?ciszy "+EDGE
NEW=r"(?:(?:w|do) (?:osobnej|nowej|drugiej) kopii|i (?:zrob|utworz|przygotuj|zapisz) (?:osobna|nowa|druga) kopie|(?:zapisz )?jako @output@|(?:i )?zapisz w nowym pliku @output@)"
TAIL=r"(?: (?:bez zmian oryginalu|oryginal bez zmian|nie zmieniaj oryginalu|nie nadpisuj niczego|zachowaj oryginal))?"
# Every word in an accepted request is accounted for; no unknown action tail.
COPY_FULL=re.compile(r"^(?:"+COPY+r"(?: (?:jako|do pliku) @output@)?|"+TRIM+r" "+NEW+r"(?: jako @output@)?)"+TAIL+r"$")
TRIM_ONLY=re.compile(r"^"+TRIM+TAIL+r"$")
LEAD=re.compile(r"^(?:(?:usun|wytnij|przytnij|obetnij) (?:cyfrowa )?cisze\b|(?:zrob|utworz|przygotuj|zapisz) (?:mi )?(?:(?:osobna|nowa|druga) )?kopie(?: (?:tego )?(?:nagrania|dzwieku|wav))? bez (?:cyfrowej )?ciszy\b)")
def confirmation_text(text):return " ".join(re.sub(r"[,;]"," ",fold(text)).split()).rstrip(" .!?")
ACCEPT={"tak","tak zrob kopie","zrob kopie","tak zapisz kopie","zrob osobna kopie"}
def parse(text):
    if not isinstance(text,str) or not text.strip() or len(text)>400:return None
    if wav_trim057.request(text) is not None:return None # exact established direct command owns its own scope
    t=' '.join(fold(text).split()).rstrip(" .!?")
    if sensitive(text) or scrub(text)!=text:return ('hold',None) if LEAD.match(t) else None
    names=re.findall(r"(?<![A-Za-z0-9_./-])([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\.wav)(?![A-Za-z0-9_./-])",text,re.I)
    output=names[0] if len(names)==1 and NAME.fullmatch(names[0]) else None
    if output:t=t.replace(fold(output),"@output@",1)
    t=' '.join(re.sub(r"[,;]"," ",t).split())
    if COPY_FULL.fullmatch(t) and t.count("@output@")==len(names):return ('copy',output)
    if TRIM_ONLY.fullmatch(t) and not names:return ('offer',None)
    return ('hold',None) if LEAD.match(t) else None
def reply(text,a):
    if not isinstance(a,dict):return None
    t=confirmation_text(text)
    if OFFER_KEY in a:
        if t in ACCEPT:return ('accept',None)
        if re.match(r"^(?:tak )?(?:zrob|zapisz|utworz) (?:osobna )?kopie\b",t) or re.match(r"^tak\b.*\b(?:wyslij|usun|nadpisz|zapisz)\b",t):return ('hold',None)
    if CHOICE in a:
        m=re.fullmatch(r"(?:wybieram |wybierz |opcja |numer )?([1-6])",t)
        if m:return ('choose',int(m[1]))
        if re.match(r'^(?:wybieram |wybierz |opcja |numer )?[1-6]\b',t):return ('hold',None)
    return parse(text)
def audio(steps,reports):
    return [(s.path,report) for s,report in zip(steps,reports) if s.kind=="wav"]
def names(rows):return [p for p,_ in rows]
def safe_name(source,used):
    stem=re.sub(r"[^a-zA-Z0-9_-]+","-",fold(Path(source).stem)).strip("-_")[:48] or "nagranie"
    for i in range(1,101):
        name=stem+"-bez-ciszy"+("" if i==1 else f"-{i}")+".wav"
        if name.casefold() not in used:return name
    raise FileExistsError("no free copy name")
def occupied(root):
    out=set()
    for i,p in enumerate(root.iterdir()):
        if i>=2000:raise ValueError("metadata cap")
        out.add(p.name.casefold())
    return out
def plan_for(goal_sha,project,source,output):
    return build(goal_sha,project,[{"id":"inspect","tool":"wav_pcm_read","effect":"local_read","args":{"path":source}},{"id":"trim","tool":"wav_trim_edges_new","effect":"local_candidate","args":{"source":source,"output":output}}],network="none",max_steps=2)
def properties(raw):
    # The converter enforces canonical fmt/data, PCM16 mono/stereo and bounds.
    # This independent check verifies the output's exact retained segment too.
    wav_check055.report(raw)
    if raw[12:16]!=b"fmt " or raw[36:40]!=b"data" or struct.unpack_from("<I",raw,16)[0]!=16:raise ValueError("canonical WAV")
    ch,rate=struct.unpack_from("<HI",raw,22);align=2*ch;n=struct.unpack_from("<I",raw,40)[0]
    if n+44!=len(raw) or n%align:raise ValueError("PCM")
    return n//align,rate,ch
def prepare_bytes(raw):
    out,lead,tail,frames,rate=wav_trim057.trim(raw)
    before,oldrate,ch=properties(raw);after,newrate,newch=properties(out);align=2*ch
    if before!=frames+lead+tail or after!=frames or rate!=oldrate or newrate!=rate or ch!=newch or out[44:]!=raw[44+lead*align:len(raw)-tail*align]:raise ValueError("retained samples")
    return out,before,frames,rate,ch,lead,tail
def anchor(spec):
    return {"kind":"project_read",MARK:True,"project":spec["project"],"goal_sha":spec["goal_sha"],"plan_sha":spec["plan_sha"],"spec_sha":spec["spec_sha"]}
def observe(chat,spec):
    if chat.project_key()!=spec["project"]:raise ValueError("scope")
    src=safe_path(chat.s.w.root,spec["source"],{".wav"});dst=safe_path(chat.s.w.root,spec["output"],{".wav"})
    if src.samefile(dst):raise ValueError("same file")
    a,b=read(src),read(dst);out,before,frames,rate,ch,lead,tail=prepare_bytes(a)
    if b!=out:raise ValueError("retained bytes")
    return dict(format="wav",project=chat.project_key(),source=spec["source"],source_sha=digest(a),output=spec["output"],output_sha=digest(b),size=len(b),source_frames=before,frames=frames,rate=rate,channels=ch,lead=lead,tail=tail)
def report(spec,recovery=False):
    first=("Sprawdziłem istniejącą kopię WAV " if recovery else "Zapisano nową kopię WAV ")+spec["output"]+". "
    text=first+f"Usunięto {spec['lead']} zerowych ramek z początku i {spec['tail']} z końca; pozostało {spec['frames']} ramek przy {spec['rate']} Hz, kanały {spec['channels']}. Każda pozostawiona próbka ma identyczne bajty. Oryginał {spec['source']} ma tę samą sumę SHA-256. "
    return text+("Odczyt potwierdza istniejące bajty; nie ponawiałem zapisu." if recovery else "Nie nadpisałem żadnego pliku; odczytałem kopię i potwierdziłem wynik. Nie usuwałem cichych, ale niezerowych próbek.")
def execute(chat,text,prior,path,prior_report,output,progress):
    store=receipt.ChatStore(chat,receipt.WAV_KEY);spec=None;begun=False;prepared=False
    import research_stop059
    try:
        row=receipt.load(store)
        if row and row["phase"]!="verified":return chat.result(UNCERTAIN,anchor=anchor(row["spec"]) if row["spec"]["project"]==chat.project_key() else None)
        with research_stop059.local_goal_window068() as cancelled:
            if cancelled():return chat.result("Przerwałem przed odczytem; nie utworzyłem kopii.",anchor=prior)
            root=chat.s.w.root;src=safe_path(root,path,{".wav"})
            output=output or safe_name(path,occupied(root))
            if not NAME.fullmatch(output) or not receipt._path(output,'.wav'):return chat.result(COLLISION,anchor=prior)
            dst=safe_path(root,output,{".wav"},must_exist=False);absent(dst)
            plan=plan_for(digest(text),chat.project_key(),path,output)
            if progress:progress("1/2 Sprawdzam aktualny WAV i zgodność wcześniejszego pomiaru…")
            raw=read(src)
            if wav_check055.report(raw)!=prior_report:return chat.result(STALE,anchor=prior)
            if cancelled():return chat.result("Przerwałem przed przygotowaniem kopii.",anchor=prior)
            if progress:progress("2/2 Przycinam tylko zerowe ramki na obu brzegach i sprawdzam kopię…")
            data,before,frames,rate,ch,lead,tail=prepare_bytes(raw)
            spec=receipt.wav_spec(plan["goal_sha"],plan["project"],plan["plan_sha"],path,digest(raw),output,digest(data),len(data),before,frames,rate,ch,lead,tail)
            if not valid_result(plan["steps"][0],step_result(plan["steps"][0],"verified",{"source_sha":spec["source_sha"],"frames":before,"rate":rate,"channels":ch},prior_report)):raise ValueError("result")
            if cancelled():return chat.result("Przerwałem przed zapisem; nie utworzyłem kopii.",anchor=prior)
            if chat.project_key()!=plan["project"] or digest(read(safe_path(root,path,{".wav"})))!=spec["source_sha"]:return chat.result(STALE,anchor=prior)
            absent(dst);receipt.prepare(store,spec);prepared=True
            if cancelled():receipt.cancel(store,spec);return chat.result("Przerwałem przed zapisem; nie utworzyłem kopii.",anchor=anchor(spec))
            receipt.begin_write(store,spec);begun=True
            if cancelled():return chat.result(UNCERTAIN,anchor=anchor(spec))
            publish(dst,data)
            final=receipt.verify(store,spec,lambda:observe(chat,spec))
            if final["phase"]!="verified":return chat.result(UNCERTAIN,anchor=anchor(spec))
            done=step_result(plan["steps"][1],"verified",{"source_sha":spec["source_sha"],"output_sha":spec["output_sha"],"frames":frames,"rate":rate,"channels":ch},report(spec))
            return chat.result(done["message"],anchor=anchor(spec))
    except FileExistsError:return chat.result(UNCERTAIN if begun else COLLISION,anchor=anchor(spec) if begun and spec else prior)
    except (ValueError,OSError,TypeError,KeyError,RuntimeError,struct.error):
        return chat.result(UNCERTAIN if begun or prepared else UNSUPPORTED,anchor=anchor(spec) if spec and (begun or prepared) else prior)
def handle_goal(chat,text,a,mode,steps,reports,progress):
    if mode[0]=="hold":return chat.result(HOLD,anchor=a)
    if len(steps)!=len(reports):return chat.result(PARTIAL,anchor=a)
    rows=audio(steps,reports)
    if not rows:return chat.result("Nie ma potwierdzonego odczytu WAV w poprzednim celu; nie tworzę kopii.",anchor=a)
    kind,value=mode
    if kind=="accept":
        claim=a.get(OFFER_KEY)
        raw=source_text(chat,claim.get("request_sha")) if isinstance(claim,dict) else None
        if not raw or parse(raw)!=("offer",None) or claim.get("paths")!=names(rows):return chat.result(HOLD,anchor=a)
        kind,value="copy",None
    if kind=="choose":
        claim=a.get(CHOICE)
        if not isinstance(claim,dict) or claim.get("paths")!=names(rows) or not 1<=value<=len(rows):return chat.result(HOLD,anchor=a)
        raw=source_text(chat,claim.get("request_sha"));parsed=parse(raw)
        if parsed!=("copy",claim.get("output")) and not (parsed==("offer",None) and claim.get("output") is None and isinstance(claim.get("accept_sha"),str) and confirmation_text(source_text(chat,claim["accept_sha"]) or "") in ACCEPT):return chat.result(HOLD,anchor=a)
        path,report_text=rows[value-1];return execute(chat,text,a,path,report_text,claim.get("output"),progress)
    if kind=="offer":return chat.result(OFFER,anchor={**a,OFFER_KEY:{"request_sha":digest(text),"paths":names(rows)}})
    if len(rows)>1:
        prior_request=a.get(OFFER_KEY,{}) if mode[0]=="accept" else {}
        claim={"paths":names(rows),"request_sha":prior_request.get("request_sha",digest(text)),"output":value,"accept_sha":digest(text) if mode[0]=="accept" else None}
        return chat.result("Które wcześniejsze nagranie przyciąć? "+", ".join(f"{i}. {p}" for i,(p,_) in enumerate(rows,1))+". Nie rozpocząłem odczytu ani zapisu.",anchor={**a,CHOICE:claim})
    path,report_text=rows[0];return execute(chat,text,a,path,report_text,value,progress)
def active(chat,a,row):
    if not row:return None
    s=row["spec"]
    if s.get("format")!="wav" or s["project"]!=chat.project_key() or plan_for(s["goal_sha"],s["project"],s["source"],s["output"])["plan_sha"]!=s["plan_sha"]:return None
    if isinstance(a,dict) and all(a.get(k)==v for k,v in anchor(s).items()):return s
    last=chat.db.execute("SELECT role,content,context_reset FROM chat_messages ORDER BY id DESC LIMIT 1").fetchone()
    if last and last[0]=="user" and not last[2] and digest(last[1])==s["goal_sha"]:return s
    return None
def recovery_action(text):
    t=' '.join(fold(text).split()).rstrip(" .!?")
    if t in ("sprawdz zapis kopii wav","zweryfikuj zapis kopii wav","wznow zapis kopii wav"):return "verify"
    if t=="odrzuc zapis kopii wav":return "discard"
    if t in ("sprawdz zapis kopii","zweryfikuj zapis kopii","wznow zapis kopii"):return "generic_verify"
    if t=="odrzuc zapis kopii":return "generic_discard"
    from task_status067 import request as status
    return "status" if status(text) else None
def recover(chat,text,a):
    action=recovery_action(text);verify=action=="verify";discard=action=="discard";generic=action in ("generic_verify","generic_discard")
    if action is None:return None
    store=receipt.ChatStore(chat,receipt.WAV_KEY);s=None
    try:
        row=receipt.load(store);s=active(chat,a,row)
        if generic and s:verify=action=="generic_verify";discard=not verify
        if action=="status" and s:
            chat.add("user",text);return chat.result(("Zapis kopii WAV został wcześniej potwierdzony." if row["phase"]=="verified" else "Zapis kopii WAV jest wstrzymany lub niepotwierdzony.")+" Nie wykonuję pracy w tle.",anchor=anchor(s))
        if not (verify or discard):return None
        if discard and row and row["spec"].get("format")=="wav" and row["spec"]["project"]==chat.project_key():s=row["spec"]
        chat.add("user",text)
        if s is None:return chat.result("Nie mam potwierdzonego zapisu kopii WAV z tego celu i projektu. Niczego nie tworzę.")
        if discard:receipt.discard(store,s);return chat.result("Odrzuciłem tylko lokalny zapis kopii WAV. Nie usunąłem ani nie zmieniłem plików.")
        state=receipt.verify(store,s,lambda:observe(chat,s),recovery=True)
        return chat.result(report(s,True) if state["phase"]=="verified" else UNCERTAIN,anchor=anchor(s))
    except (ValueError,OSError,TypeError,KeyError,RuntimeError):
        return chat.result(UNCERTAIN,anchor=anchor(s) if s else None) if verify or discard else None
