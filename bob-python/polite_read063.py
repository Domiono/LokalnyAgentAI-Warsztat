"""Polite Polish wrappers for explicit read-only diagnostic routes. Preserve paths."""
import re
PREFIX=re.compile(r"(?iu)^(?:bob(?:ie)?[, ]+)?(?:(?:czy\s+)?(?:możesz|mozesz|mógłbyś|moglbys|mogłabyś|moglabys|mógłbyś\s+mi|moglbys\s+mi|dasz\s+radę|dasz\s+rade)\s+(?:mi\s+)?|proszę[, ]+|prosze[, ]+|czy\s+da\s+się\s+|czy\s+da\s+sie\s+)")
VERBS={"sprawdzić":"sprawdź","sprawdzic":"sprawdź","przeanalizować":"przeanalizuj","przeanalizowac":"przeanalizuj","ocenić":"oceń","ocenic":"oceń","porównać":"porównaj","porownac":"porównaj","zestawić":"zestaw","zestawic":"zestaw"}
def canonical(text):
 if not isinstance(text,str) or len(text)>350 or "\n" in text or "\r" in text:return text
 m=PREFIX.match(text.strip())
 if not m:return text
 tail=text.strip()[m.end():];v=re.match(r"(?iu)^([\wąćęłńóśźż]+)(?=\s|,|$)",tail)
 if not v:return text
 verb=v[1].lower()
 if verb in VERBS:return VERBS[verb]+tail[v.end():]
 if verb in ("sprawdź","sprawdz","przeanalizuj","oceń","ocen","porównaj","porownaj","zestaw"):return tail
 return text
