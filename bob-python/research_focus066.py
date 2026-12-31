"""One selective query retry from the original user's exact words, not page instructions."""
import re
import research,research_refine061,web_search,web_terms059
def plan(q,rows):
 if not rows or not research_refine061.safe(q) or not re.fullmatch(r"[\wąćęłńóśźżĄĆĘŁŃÓŚŹŻ -]+",q):return None
 keys=research._terms(q)
 if not 3<=len(keys)<=8:return None
 words=q.split()
 # Do not reinterpret negations, alternatives, constraints or scopes.
 if set(web_search.fold(q).split()) & {"nie","bez","lub","albo","tylko","oprocz","versus","vs"}:return None
 if any(c.isdigit() for c in q):return None
 covered=set()
 for row in rows:
  if row.get("section_context066"):return None
  for i in row.get("citation_indexes",[]):
   if type(i)!=int or not 0<=i<len(row.get("excerpts",[])):continue
   text=row["excerpts"][i]
   exact,similar=web_terms059.match(keys,set(re.findall(r"[a-z0-9]+",web_search.fold(text))))
   if exact|similar==keys:return None
   covered|=exact|similar
 missing=keys-covered
 # Focus a contiguous pair that has one absent and one observed word. This
 # avoids semantic invention and never drops the remaining query constraints.
 for i in range(len(words)-1):
  a,b=map(web_search.fold,words[i:i+2])
  if a in keys and b in keys and ((a in missing and b in covered) or (b in missing and a in covered)):
   return web_search.check_query(" ".join(words[:i]+['"'+words[i]+" "+words[i+1]+'"']+words[i+2:]))
 return None
