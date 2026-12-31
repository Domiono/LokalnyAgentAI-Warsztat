"""Small deterministic extractive summary/keyword selector for current chat drafts."""
import re
from collections import Counter
from natural_chat import fold
from personal_memory import sensitive
from text_workshop065 import source,digest,HOLD
BAD="Nie znalazłem jednoznacznych zdań do wyciągu. Zachowuję pełny tekst bez zmian."
STOP=set("jest sa byl byla byly bedzie oraz albo lub czyli ale aby zeby sie ten tego tych taki taka tak jak jaka jakie przez przy dla nad pod bez mozna mamy mozemy tylko czy ktory ktora ktore gdzie kiedy bardzo jeszcze tego potem".split())
ABBR=set("dr prof mgr inz nr np itp itd pkt str in im sw r".split())
ENDS=("owego","owym","owych","ymi","ych","ego","ej","ym","ami","ach","om","em","ow","ie","a","u","y","i","e")
def request(text):
    if not isinstance(text,str) or len(text)>160:return None
    t=" ".join(fold(text).split()).rstrip(" .!?")
    m=re.fullmatch(r"(?:stresc|podsumuj) (?:ten|ostatni|biezacy) tekst(?: w ([1-5]) (?:zdaniu|zdaniach))?",t)
    if m:return ("summary",int(m[1] or "3"))
    m=re.fullmatch(r"(?:pokaz|wybierz|znajdz) zdania o (.{3,80}) z (?:(?:tego|ostatniego|biezacego) )?tekstu",t)
    if m and not sensitive(m[1]):return ("topic",m[1])
    return None
def words(s):
    out=set()
    for w in re.findall(r"[a-z0-9]{3,48}",fold(s)):
        if w in STOP:continue
        for e in ENDS:
            if w.endswith(e) and len(w)-len(e)>=4:
                w=w[:-len(e)];break
        out.add(w)
    return out
def sentences(s):
    # Break on punctuation+space/end or paragraph break; common Polish
    # abbreviations don't invent sentences. Return original slices.
    result=[];start=0
    for m in re.finditer(r'[.!?]+[”"’»]?(?=\s|$)|\r?\n[ \t]*\r?\n',s):
        v=m[0]
        if v.startswith(".") and m.end()<len(s):
            token=re.search(r"[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]+$",s[start:m.start()])
            if token and fold(token[0]) in ABBR:continue
        end=m.start() if v.startswith(("\r","\n")) else m.end()
        part=s[start:end].strip()
        if part:result.append(part)
        start=m.end()
    part=s[start:].strip()
    if part:result.append(part)
    return result if len(result)<=80 else []
def extract(s,cmd):
    seq=sentences(s)
    if not seq:return None
    terms=[words(x) for x in seq]
    if not any(terms):return None
    if cmd[0]=="topic":
        wanted=words(cmd[1])
        if not wanted:return None
        candidates=[(len(v&wanted),i) for i,v in enumerate(terms) if wanted<=v]
        ranks=sorted(candidates,key=lambda x:(-x[0],x[1]))[:5]
        ids=sorted(i for _,i in ranks)
        heading="Wyciąg dopasowany słowami do tematu"
    else:
        freq=Counter(t for v in terms for t in v);selected=[]
        for _ in range(min(cmd[1],len(seq))):
            def score(i):
                v=terms[i];base=sum(freq[t] for t in v)/max(1,len(v))+(0.10 if i==0 else 0)
                overlap=max((len(v&terms[k])/max(1,len(v|terms[k])) for k in selected),default=0)
                return (base-0.6*overlap,-i)
            best=max((i for i in range(len(seq)) if i not in selected),key=score)
            selected.append(best)
        ids=sorted(selected);heading="Wyciąg najważniejszych zdań według powtarzalności słów"
    if not ids:return None
    out=[seq[i] for i in ids]
    if sum(map(len,out))>4000:return None
    return heading+" ("+str(len(out))+" wybranych oryginalnych zdań):\n"+"\n".join("• "+x for x in out)+"\nNie dopisuję faktów; to wyciąg tekstowy, nie pełna interpretacja."
def handle(chat,text,cmd,anchor):
    draft=source(chat,anchor)
    chat.add("user",text)
    if draft is None:return chat.result(HOLD)
    from text_workshop065 import repair_anchor
    body,a=draft;keep=repair_anchor(body,a)
    return chat.result(extract(body,cmd) or BAD,anchor=keep)
