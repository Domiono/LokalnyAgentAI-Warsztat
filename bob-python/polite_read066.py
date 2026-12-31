"""Conservative Polish request-envelope normalization shared by local read adapters.
Never changes arguments, turns negation into action, or forwards a normalized
request to a writer, network or model planner."""
import re
from natural_chat import fold
from polite_read063 import canonical as legacy
HOLD="Rozpoznałem prośbę o odczyt połączoną z dodatkową zmianą lub uruchomieniem. Na razie niczego nie wykonuję. Podaj osobno sprawdzenie, a potem zmianę."
# This grammar recognizes speech acts, not specific filenames or tools.
PREFIX=re.compile(r"(?iu)^(?:(?:hej|cześć|czesc|bob|bobie|pracusiu|asystencie)[, ]+){0,3}(?:(?:czy\s+)?(?:możesz|mozesz|mógłbyś|moglbys|mogłabyś|moglabys|dałbyś\s+radę|dalbys\s+rade|dasz\s+radę|dasz\s+rade|uda\s+ci\s+się|uda\s+ci\s+sie|dałoby\s+się|daloby\s+sie|da\s+się|da\s+sie)\s+(?:(?:mi|dla\s+mnie|proszę|prosze)\s+){0,3}|(?:proszę|prosze)(?:\s+cię|\s+cie)?[, :]+|(?:mam\s+prośbę|mam\s+prosbe)[, :]+|(?:chciałbym|chcialbym|chciałabym|chcialabym|chcę|chce|zależy\s+mi|zalezy\s+mi|potrzebuję|potrzebuje)[, ]+(?:żebyś|zebys|abyś|abys|byś|bys)[, ]+|(?:byłbym\s+wdzięczny|bylbym\s+wdzieczny|byłabym\s+wdzięczna|bylabym\s+wdzieczna)[, ]+(?:gdybyś|gdybys)[, ]+)")
VERBS={
 "sprawdz":("sprawdzić","sprawdził","sprawdziła","sprawdź"),
 "przeanalizuj":("przeanalizować","przeanalizował","przeanalizowała","przeanalizuj"),
 "ocen":("ocenić","ocenił","oceniła","oceń"),
 "porownaj":("porównać","porównał","porównała","porównaj"),
 "zestaw":("zestawić","zestawił","zestawiła","zestaw"),
 "podsumuj":("podsumować","podsumował","podsumowała","podsumuj"),
 "pokaz":("pokazać","pokazał","pokazała","pokaż"),
 "znajdz":("znaleźć","znalazł","znalazła","znajdź"),
 "oblicz":("obliczyć","obliczył","obliczyła","oblicz"),
 "policz":("policzyć","policzył","policzyła","policz"),
 "przelicz":("przeliczyć","przeliczył","przeliczyła","przelicz")
}
IMPERATIVE={"sprawdz":"Sprawdź","przeanalizuj":"Przeanalizuj","ocen":"Oceń","porownaj":"Porównaj","zestaw":"Zestaw","podsumuj":"Podsumuj","pokaz":"Pokaż","znajdz":"Znajdź","oblicz":"Oblicz","policz":"Policz","przelicz":"Przelicz"}
LOOKUP={fold(v):IMPERATIVE[k] for k,variants in VERBS.items() for v in variants}
WORD=re.compile(r"(?iu)^([a-ząćęłńóśźż]+)(?=\s|,|:|$)")
# A side effect in a separate clause after a read is not silently discarded.
MIXED=re.compile(r"(?:[;,]|\b(?:i|oraz|potem|nastepnie|a\s+potem|pozniej)\b)\s*(?:od\s+razu\s+|tez\s+|takze\s+|prosze\s+)*(?:zapisz|zapisac|zapisal|zapisala|zapisuj|zmien|zmienic|zmienil|zmienila|zmieniaj|napraw|naprawic|naprawil|naprawila|naprawiaj|popraw|poprawic|poprawil|poprawila|poprawiaj|usun|usunac|usunal|usunela|usuwaj|skasuj|skasowac|skasowal|skasowala|nadpisz|nadpisac|nadpisal|nadpisala|nadpisuj|dodaj|dodac|dodal|dodala|utworz|utworzyc|utworzyl|utworzyla|wygeneruj|wygenerowac|wygenerowal|wygenerowala|stworz|stworzyc|stworzyl|stworzyla|uruchom|uruchomic|uruchomil|uruchomila|uruchamiaj|wykonaj|wykonac|wykonal|wykonala|wyslij|wyslac|wyslal|wyslala|opublikuj|opublikowac|opublikowal|opublikowala|wdroz|wdrozyc|wdrozyl|wdrozyla|zrob|zrobic|zrobil|zrobila|zatwierdz|zatwierdzic|zatwierdzil|zatwierdzila|zacommituj|skomituj|commit|push)(?=\s|$|[?!])")
def normalize(text):
    """Return (canonical read-only candidate, hold mixed request)."""
    if not isinstance(text,str) or len(text)>350 or "\n" in text or "\r" in text:return text,False
    s=text.strip();m=PREFIX.match(s)
    if not m:return legacy(text),False
    tail=s[m.end():];v=WORD.match(tail)
    if not v:return text,False
    verb=fold(v[1])
    if verb not in LOOKUP:
        # Positive request to state a fact/question; preserve exact argument.
        if verb in ("powiedziec","powiedzial","powiedziala","powiedz"):
            rest=tail[v.end():].lstrip(" ,:")
            if re.match(r"(?iu)^(?:mi\s+)?(?:jaki[e]?|jaką|jaka|ile|czy)\s+",rest):
                rest=re.sub(r"(?iu)^mi\s+","",rest,count=1)
                if MIXED.search(fold(rest)):return text,True
                return rest,False
        return text,False
    rest=tail[v.end():]
    if MIXED.search(fold(rest)):return text,True
    if ";" in rest or re.search(r"(?iu)\b(?:gdybym|gdyby|hipotetycznie|cytuję|cytuje|przykładowo|przykladowo)\b",rest):return text,False
    if not rest.strip():return text,False
    candidate=LOOKUP[verb]+rest
    # Strip courtesy only in an explicit terminal phrase; never alter a path or literal.
    candidate=re.sub(r"(?iu),\s*(?:proszę|prosze|jeśli możesz|jesli mozesz)\s*[.!?]?$","",candidate).strip()
    return candidate,False
