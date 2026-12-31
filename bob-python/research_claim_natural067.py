"""Conservative natural yes/no public capability questions."""
import re
from natural_chat import fold
import research_claim065 as claim,public_web
PUBLIC_SUBJECT=re.compile(r"^(?:silnik|program|pakiet|system|narzedzie|aplikacja|oprogramowanie|urzadzenie|format|platforma|usluga|serwis|biblioteka|firma|instytucja|muzeum|lotnisko|model|produkt)\s+\S+")
def request(text):
 if not isinstance(text,str) or len(text)>150 or public_web.domains(text):return None
 match=re.fullmatch(r"(?iu)czy\s+(.+)[?]",text.strip())
 if not match:return None
 statement=match[1].strip()
 spec=claim.request("Sprawdź w internecie, czy "+statement)
 if not spec:return None
 words=fold(spec[0]).split();idx=spec[1]
 # Explicit subject category and name, capability relation, and concrete object.
 if not PUBLIC_SUBJECT.match(" ".join(words[:idx])) or words[idx] not in ("obsluguje","wspiera","dopuszcza","oferuje"):return None
 if set(words)&{"ten","ta","to","tego","tam","tutaj","on","ona","jego","jej","ich","tenze","siebie","nam","mnie"}:return None
 return spec
