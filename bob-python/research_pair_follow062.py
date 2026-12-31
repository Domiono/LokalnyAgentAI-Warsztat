"""Refine a prior explicit two-topic comparison; do not broaden or swap subjects."""
import re
from natural_chat import fold
from research_pair062 import safe
HOLD="Najpierw porównaj dwa publiczne tematy. Nie zgaduję ani nie wysyłam prywatnego kontekstu."
def request(text,anchor):
 if not isinstance(anchor,dict) or anchor.get("kind")!="research" or anchor.get("research_pair062") is not True:return None
 if not isinstance(text,str) or len(text)>150:return None
 t=" ".join(fold(text).split()).rstrip(" .!?")
 direct={"a ile to kosztuje":"ceny","a ile kosztuja":"ceny","a jakie sa wymagania sprzetowe":"wymagan sprzetowych","a jaka jest licencja":"licencji","a jakie sa licencje":"licencji"}
 if t in direct:return direct[t]
 m=re.fullmatch(r"a (?:pod katem|co z) (.{2,65})",t)
 if not m:return None
 facet=m[1]
 return {"cena":"ceny","kosztem":"kosztow","koszty":"kosztow","licencja":"licencji","wymaganiami sprzetowymi":"wymagan sprzetowych"}.get(facet,facet)
def plan(anchor,facet):
 if not isinstance(anchor,dict) or anchor.get("kind")!="research" or anchor.get("research_pair062") is not True:return None
 p=anchor.get("research_pair_topics062")
 if not isinstance(p,list) or len(p)!=2:return None
 a,b=(safe(x) if isinstance(x,str) else None for x in p);f=safe(facet)
 if not a or not b or not f or fold(a)==fold(b):return None
 return a,b,f
