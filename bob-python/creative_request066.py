"""Affirmative Polish creation envelopes and mixed-output detection.
Normalization selects existing creative planners; does not execute a task."""
import re
from polite_read066 import PREFIX,WORD
from natural_chat import fold
GREETING=re.compile(r"^(?:(?:hej|czesc|bob|bobie|pracusiu|asystencie)[, ]+){1,3}")
DESIRE=re.compile(r"^(?:chcialbym|chcialabym|potrzebuje|poprosze(?: o)?|prosze o|chce otrzymac|chce)\s+(?:mi\s+)?")
MODIFIER=r"(?:now\w*|prost\w*|realistycz\w*|fotorealistycz\w*|ladn\w*|kolorow\w*|szczegolow\w*|drewnian\w*|metalow\w*|czerwon\w*|niebiesk\w*|brazow\w*|czarn\w*|bial\w*|wysokiej jakosci|szybk\w*|lokaln\w*)"
ASSET=r"(?:zdjec\w*|fotografi\w*|fotk\w*|obraz\w*|portret\w*|ilustracj\w*|wizualizacj\w*|render\w*|model\w* 3d|3d model\w*|rekwizyt\w*|tekstur\w*|material\w* pbr)"
DIRECT_HEAD=re.compile(rf"^(?:{MODIFIER}\s+){{0,5}}{ASSET}\b")
ACTION_MAP={
 "stworz":"stworz stworzyc stworzyl stworzyla",
 "wygeneruj":"wygeneruj wygenerowac wygenerowal wygenerowala",
 "przygotuj":"przygotuj przygotowac przygotowal przygotowala",
 "narysuj":"narysuj narysowac narysowal narysowala",
 "namaluj":"namaluj namalowac namalowal namalowala",
 "utworz":"utworz utworzyc utworzyl utworzyla",
 "zbuduj":"zbuduj zbudowac zbudowal zbudowala",
 "wymodeluj":"wymodeluj wymodelowac wymodelowal wymodelowala",
 "generuj":"generuj generowac generowal generowala",
 "zrob":"wykonaj wykonac wykonal wykonala zrob zrobic zrobil zrobila zrobisz"
}
LOOKUP={v:k for k,variants in ACTION_MAP.items() for v in variants.split()}
NEGATIVE=re.compile(r"\bnie\s+(?:generuj|generowac|generowal|generowala|wygeneruj|wygenerowac|tworz|tworzyc|stworz|stworzyc|zrob|zrobic|przygotowuj|przygotuj|przygotowac|renderuj|renderowac|modeluj|wymodeluj|wymodelowac|uruchamiaj|uruchom|uruchomic)\b")
CONJ=re.compile(rf"\b(?:i|oraz|lub|albo|a potem|nastepnie)\s+(?:{MODIFIER}\s+){{0,5}}$")
EXPLICIT_SECOND=re.compile(rf"\b(?:i|oraz|lub|albo|a potem|nastepnie)\s+(?:zrob\w*|stworz\w*|wygeneruj\w*|przygotuj\w*|zbuduj\w*|narysuj\w*)\s+(?:{MODIFIER}\s+){{0,5}}$")
HOLD="Rozpoznałem prośbę o utworzenie zasobu, ale zaznaczasz, żeby go jeszcze nie tworzyć lub nie uruchamiać. Niczego nie przygotowałem ani nie wysłałem."
MULTI="W tej prośbie są różne rezultaty do utworzenia. Wybierz jeden: obraz, model 3D albo teksturę. Jeśli chcesz kilka, zleć je osobno. Na razie niczego nie przygotowałem ani nie wysłałem."
def candidate(text):
    """Folded canonical creation envelope, or original folded text."""
    if not isinstance(text,str) or len(text)>350 or "\n" in text or "\r" in text:return text
    t=fold(text)
    m=PREFIX.match(t)
    rest=t[m.end():] if m else t
    greet=GREETING.match(rest)
    if greet:rest=rest[greet.end():]
    if m or greet:
        v=WORD.match(rest)
        if v and v[1] in LOOKUP:return LOOKUP[v[1]]+rest[v.end():]
    # Desired object is explicit and the next noun must be an asset head.
    original=GREETING.sub("",t,count=1)
    for remaining in (rest,original):
        desire=DESIRE.match(remaining)
        if desire:
            body=remaining[desire.end():]
            if DIRECT_HEAD.match(body):return "zrob "+body
    return text
def ambiguity(tail,hits):
    if not hits:return None
    if NEGATIVE.search(tail):return "creative_hold"
    ordered=sorted(hits,key=lambda x:x[0]);first=ordered[0];seen={first[1]};dependent=False
    for start,kind,hit in ordered[1:]:
        if kind in seen:continue
        seen.add(kind);gap=tail[first[2].end():start]
        if EXPLICIT_SECOND.search(gap) or not dependent and CONJ.search(gap):return "creative_multi"
        # "zdjęcie modelu 3D" or "model z teksturą" describes one output.
        dependent=True
    return None
