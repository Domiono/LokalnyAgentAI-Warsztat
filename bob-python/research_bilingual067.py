"""Conservative bilingual public-document query recovery with preserved named topic."""
import re
from natural_chat import fold
import research_refine061,research,page_evidence
# Exact established multiword technical equivalents only; no translation of
# unknown names, versions, measurements, private context or source contents.
PHRASES={
 "sledzenie promieni":"ray tracing","sledzenia promieni":"ray tracing",
 "kompresja tekstur":"texture compression","kompresji tekstur":"texture compression",
 "animacja szkieletowa":"skeletal animation","animacji szkieletowej":"skeletal animation",
 "renderowanie odroczone":"deferred rendering","renderowania odroczonego":"deferred rendering",
 "renderowanie w przod":"forward rendering","renderowania w przod":"forward rendering",
 "odbicia w przestrzeni ekranu":"screen space reflections",
 "mapy normalnych":"normal maps","map normalnych":"normal maps",
 "mapowanie normalnych":"normal mapping","mapowania normalnych":"normal mapping",
 "wymagania systemowe":"system requirements","wymagan systemowych":"system requirements",
 "przezroczystosc alfa":"alpha transparency","przezroczystosci alfa":"alpha transparency",
 "oprogramowanie open source":"open source software",
 "kompresja bezstratna":"lossless compression","kompresji bezstratnej":"lossless compression",
 "szyfrowanie symetryczne":"symmetric encryption","szyfrowania symetrycznego":"symmetric encryption",
}
def plan(q):
 if not isinstance(q,str) or not research_refine061.safe(q) or not re.fullmatch(r"[\wąćęłńóśźżĄĆĘŁŃÓŚŹŻ .-]+",q):return None
 words=q.split();low=[fold(w) for w in words]
 if set(low)&{"nie","bez","lub","albo","tylko","oprocz","versus","vs"}:return None
 # Match a whole known criterion; leave all other words as typed.
 out=[];matches=[];remaining=[];i=0
 patterns=sorted(PHRASES,key=lambda s:-len(s.split()))
 while i<len(words):
  phrase=next((p for p in patterns if low[i:i+len(p.split())]==p.split()),None)
  if phrase:
   n=len(phrase.split());matches.append((" ".join(words[i:i+n]),PHRASES[phrase]));out.append(PHRASES[phrase]);i+=n
  else:remaining.append(words[i]);out.append(words[i]);i+=1
 if not 1<=len(matches)<=2 or not research._terms(" ".join(remaining)):return None
 target=research_refine061.safe(" ".join(out))
 if not target or target==q or not 1<=len(page_evidence.local_keys(target))<=page_evidence.MAX_QUERY_TERMS:return None
 return target,matches
