"""Conservative extractive definition from actual visible page, never from result snippets."""
import re
from public_web import fold
def subject(question):
    m=re.fullmatch(r"(?:co to(?: jest)?|czym jest|kim jest)\s+([a-z0-9 -]{2,80})[ ?.]*",fold(question.strip()))
    if not m:return None
    t=m.group(1).strip(" -")
    return t if 1<=len(t.split())<=6 else None
def sentence(row):
    # Complete first sentence, ignoring abbreviation punctuation in parentheses.
    level=0
    for i,c in enumerate(row):
        if c=="(":level+=1
        elif c==")":level=max(0,level-1)
        elif c in ".!?" and level==0 and (i+1==len(row) or row[i+1].isspace()):
            if c=="." and re.search(r"(?i)\b(?:np|m\.in|itp|tj|tzw|ok|ang|stgr|łac|r|dr)\.$",row[:i+1]):continue
            cut=row[:i+1].strip()
            return cut if 45<=len(cut)<=260 and len(cut.split())>=7 else ""
    return ""
def select(question,title,rows):
    target=subject(question)
    if not target:return ""
    t=fold(title)
    # Exact title, or exact topic before a common title separator.
    if not (t==target or re.match(re.escape(target)+r"\s+[–—\-|:]\s+",t)):return ""
    for row in rows[:300]:
        if not isinstance(row,str):continue
        f=fold(row)
        if not re.match(re.escape(target)+r"\s*(?:\([^)]{0,100}\)\s*)?(?:,\s*[a-z0-9 ]{2,65}\s*)?(?:\[\s*\d{1,4}\s*\]\s*)*(?:[–—-]\s+|(?:to|jest|oznacza)\s+)",f):continue
        excerpt=sentence(row)
        if excerpt:return excerpt
    return ""
