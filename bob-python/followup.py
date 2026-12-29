"""Recognize bounded references to the immediately preceding verified result.
No history text, model output or user message is an authority for a write.
"""
import re,unicodedata

def folded(text):
    return ''.join(c for c in unicodedata.normalize("NFKD",text.lower().replace("ł","l")) if not unicodedata.combining(c)).strip()

def request(text):
    t=folded(text).rstrip(" .!?")
    t=re.sub(r"^(?:(?:ok|dobrze|to|teraz|prosze)[, ]+)+","",t)
    if re.fullmatch(r"(?:wroc do|wznow|przywroc) (?:ostatniej poprawki|ostatnia poprawke|poprawke)",t):
        return ("resume_patch",None)
    if re.fullmatch(r"(?:popraw|napraw) (?:to|ten blad|ten problem)|(?:sprawdz|przeanalizuj)(?: to)? (?:jeszcze raz|ponownie)|sprawdz to",t):
        return ("repair_check",None)
    if re.fullmatch(r"co sie zmienilo(?:[.? !]+wyjasnij krotko)?|co zmieniles|co poprawiles|co dokladnie zmieniles",t):return ("explain_patch",None)
    m=re.fullmatch(r"(?:(?:zrob|wygeneruj|stworz)(?: (?:to|taka sama|taki sam))? )?(?:w |na )?(256|512|1024)(?:\s*[x×]\s*\1)?(?: px)?",t)
    if m:return ("material_size",int(m.group(1)))
    return (None,None)

def patch_status(old,new,current,pending):
    if current==new:return "saved"
    if current!=old:return "changed"
    return "pending" if pending else "missing"
