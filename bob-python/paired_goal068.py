"""Conservative heterogeneous read goal: every exact clause has one file,
one supported observation schema, and no unconsumed substantive words.
No free model authority, no file access in this module.
"""
import re
from pathlib import Path
from natural_chat import fold
# Each schema is (tool, existing mode, supported format, positive evidence,
# vocabulary consumed only if that evidence is present). Vocabulary covers
# actual fields returned by established adapters, not general desired results.
SCHEMAS=(
 ('hash','hash',None,r'\b(?:sha-?256|sum\w* kontroln\w*|skrot\w* kryptograficzn\w*|odcisk\w* kryptograficzn\w*)\b',r'sha-?256|sum\w*|kontroln\w*|skrot\w*|kryptograficzn\w*|odcisk\w*'),
 ('png','dimensions','.png',r'\b(?:wymiar\w*|szerokosc\w*|wysokosc\w*|rozdzielczosc\w*)\b',r'wymiar\w*|szerokosc\w*|wysokosc\w*|rozdzielczosc\w*|piksel\w*'),
 ('glb','dimensions','.glb',r'\b(?:wymiar\w*|szerokosc\w*|wysokosc\w*|glebokosc\w*)\b',r'wymiar\w*|szerokosc\w*|wysokosc\w*|glebokosc\w*|siatk\w*|metr\w*'),
 ('glbmeta','metadata','.glb',r'\b(?:metadan\w*|trojkat\w*|material\w*|tekstur\w*|prymityw\w*|animacj\w*)\b',r'metadan\w*|trojkat\w*|material\w*|tekstur\w*|prymityw\w*|animacj\w*|szacowan\w*|siatk\w*'),
 ('csvstructure','structure','.csv',r'\b(?:separator\w*|kolumn\w*|rekord\w*|(?:pust\w*|powtorzon\w*) naglowk\w*)\b',r'separator\w*|kolumn\w*|rekord\w*|naglowk\w*|pust\w*|powtorzon\w*|niezgodn\w*'),
 ('json','structure','.json',r'\b(?:duplikat\w*|powtorzon\w*|powtarz\w*)\b',r'duplikat\w*|powtorzon\w*|powtarz\w*|klucz\w*'),
 ('wav','audio','.wav',r'\b(?:probk\w*|probek|kanal\w*|czestotliwosc\w*|rms|szczyt\w*|czas trwania)\b',r'probk\w*|probek|kanal\w*|czestotliwosc\w*|hz|rms|szczyt\w*|granic\w*|zakres\w*|czas|trwania|sekund\w*'),
 ('zip','health','.zip',r'\b(?:wpis\w*|katalog\w*|szyfrowan\w*|dowiazani\w*)\b',r'wpis\w*|katalog\w*|szyfrowan\w*|dowiazani\w*'),
)
NEUTRAL=set('chce chcialbym chcialabym prosze interesuje interesuja mnie mi podaj pokaz sprawdz sprawdzic ustal oblicz policz zmierz powiedz wiedziec poznac jaki jaka jakie jakich jakiego ktory ktora ktore ile liczba liczbe liczby liczbie ilosc ilosci czy jest sa ma maja w na do z od dla oraz i a potem nastepnie najpierw pozniej plik pliku pliki plikow obraz obrazu model modelu nagranie nagrania dzwiek dzwieku archiwum paczka paczki csv json png wav zip glb dane danych 3d poprosze prosilbym prosilabym potrzebuje potrzebowalbym potrzebowalabym zalezy moglbys moglabys znac sie tez takze rowniez natomiast zas kolei o zdjecie zdjecia grafika grafiki audio obliczyc policzyc zmierzyc ustalic pokazac'.split())
COUNT=re.compile(r'\b(?:ile|liczb\w*|ilosc\w*)\b')
SIGNAL=re.compile(r'\b(?:chce|chcialbym|chcialabym|poprosze|prosilbym|prosilabym|potrzebuje|zalezy|moglbys|moglabys|podaj|pokaz|sprawdz\w*|ustal|oblicz|policz|zmierz|powiedz|interesuj\w*|ocen\w*|brzmi\w*|wyglada\w*|czy|jak\w*|ile|liczb\w*|ilosc\w*)\b')
SHARED=re.compile(r'\b(?:ich|obu|obydwu|wszystk\w*|obydwa|oba|obie|czy sa)\b')
SEPARATOR=re.compile(r'[,;]\s*(?:a\s+|potem\s+|nastepnie\s+|natomiast\s+|zaś\s+|zas\s+|z kolei\s+)?|\s+(?:i|oraz|a|potem|nastepnie|następnie|później|natomiast|zaś|zas|z kolei)\s+',re.I)
NO_GOAL=re.compile(r'\b(?:cytat|przykladow\w*|bez otwierania|nie odczytuj|nie czytaj|nie otwieraj|porown\w*|taki sam|taka sama|identyczn\w*|w przyszlosci|moglbym|moglabym|gdybym|jak to zrobic|jak (?:sprawdzic|obliczyc|policzyc|zmierzyc|ustalic|odczytac|rozpoznac|poznac))\b')
WORDS=re.compile(r'[a-z0-9-]+')
def metric(span,path):
    from goal_flow068 import NEGATED
    text=' '.join(fold(NEGATED.sub(' ',fold(span.replace(path,'')))).split())
    ext=Path(path).suffix.lower();matches=[];cue=False
    for kind,mode,suffix,evidence,vocab in SCHEMAS:
        if suffix and suffix!=ext or not re.search(evidence,text):continue
        cue=True
        if kind in ('glbmeta','zip') and not COUNT.search(text) and not re.search(r'\bmetadan\w*\b',text):continue
        if kind=='csvstructure' and not COUNT.search(text) and not re.search(r'\bseparator\w*\b',text):continue
        if kind=='json' and not re.search(r'\bklucz\w*\b',text):continue
        if kind=='glbmeta' and re.search(r'\b(?:wymiar\w*|szerokosc\w*)\b',text):continue
        if re.fullmatch(r"[a-z0-9\s,.;:!?-]+",text) and all(w in NEUTRAL or re.fullmatch(vocab,w) for w in WORDS.findall(text)):matches.append(kind)
    own_scope=bool(re.match(r"^(?:(?:a|i|oraz|natomiast|zas|z kolei)\s+)?(?:dla|w pliku|z pliku)\b",text))
    return (matches[0] if len(matches)==1 else None),cue,bool(SIGNAL.search(text) or own_scope)
def compatible(kind,path):
    import goal_flow068 as g
    spec=next(((mode,suffix) for k,mode,suffix,_,_ in SCHEMAS if k==kind),None)
    return bool(spec and g.lexical_path(path) and (spec[1] is None or spec[1]==Path(path).suffix.lower()) and g.kinds_for(spec[0],path)==(kind,))
def interpret(text):
    import goal_flow068 as g
    if not isinstance(text,str) or not text.strip():return None
    ms=list(g.PATH.finditer(text));ps=g.paths(text)
    if not 2<=len(ps)<=g.MAX_TARGETS:return None
    # A concrete leading local observation plus a later write/share/compare
    # is not an ordinary creative request. Fail before any generic route,
    # even when repeated names or an unsupported second clause prevent split.
    raw=g.PATH.sub(" ",fold(text));clean=g.NEGATED.sub(" ",raw)
    clean=re.sub(r"\bwykonaj (?:lokalne |podstawowe )?(?:sprawdzenie|analize|kontrole)\b","sprawdz",clean)
    risks=[m.start() for blocker in (g.WRITE,g.EXTERNAL,g.SECOND_ACTION,g.COMPARE,NO_GOAL) if (m:=blocker.search(clean))]
    if risks:
        prefix=clean[:min(risks)]
        if SIGNAL.search(prefix) and any(re.search(evidence,prefix) for _,_,_,evidence,_ in SCHEMAS):return ('hold',(),())
    if len(ms)!=len(ps):return None
    cuts=[]
    for left,right in zip(ms,ms[1:]):
        sep=list(SEPARATOR.finditer(text[left.end():right.start()]))
        if not sep:return None
        cuts.append(left.end()+sep[-1].start())
    spans=tuple(text[a:b].strip(' ,;') for a,b in zip([0]+cuts,cuts+[len(text)]))
    if any(g.paths(s)!=(p,) for s,p in zip(spans,ps)):return None
    metrics=[metric(s,p) for s,p in zip(spans,ps)]
    # Don't take over a shared generic request. Every named target needs its
    # own concrete observation or independent query; at least one concrete
    # observation OR two explicit independent predicates. Shared pronouns
    # without metrics are an existing common-health goal, not a paired goal.
    if not all(cue or ask for _,cue,ask in metrics):return None
    if not any(cue for _,cue,_ in metrics) and (SHARED.search(fold(text)) or g.RUNTIME.search(fold(text))):return None
    f=fold(text);clean=g.NEGATED.sub(' ',f)
    if not g.valid_text(text) or not all(g.lexical_path(p) for p in ps) or any(p.search(clean) for p in (g.ADVICE,g.NONREAD,g.WRITE,g.EXTERNAL,g.SECOND_ACTION,g.RUNTIME,g.COMPARE,NO_GOAL)) or re.search('[„“”`«»"]',text):return ('hold',(),())
    kinds=tuple(k for k,_,_ in metrics)
    if any(k is None or not compatible(k,p) for k,p in zip(kinds,ps)):return ('hold',(),())
    if len(set(kinds))<2:return None  # existing common-mode plan owns it
    return ('paired',ps,kinds)
