"""Bounded HTML evidence extraction using stdlib parser; never executes markup."""
import re
import page_charset059
from html.parser import HTMLParser
MAX_BLOCK=18000
MAX_DEPTH=1024
INLINE_SPACE=re.compile(r"\s+")
PARAGRAPH_BREAK=re.compile(r"\n\s*\n")
BLOCKS={"div","p","li","section","article","main","h1","h2","h3","h4","h5","h6","ul","ol","table","tr","td","th","dl","dt","dd","pre","blockquote","br","hr"}
VOID={"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
SKIP={"head","script","style","noscript","template","svg","iframe","nav","footer","aside","header","form"}
def clean(s):return " ".join(s.split())
def hidden_element(tag, attrs):
    """Shared by the link, metadata and body readers (no CSS engine)."""
    return (tag in {"script","style","noscript","template","svg","iframe"}
            or "hidden" in attrs
            or str(attrs.get("aria-hidden","")).strip().lower()=="true"
            or bool(re.search(r"(?:display\s*:\s*none|visibility\s*:\s*hidden)", attrs.get("style") or "", re.I)))
class Collector(HTMLParser):
    def __init__(self,body_only=False):
        self.body_only=body_only
        super().__init__(convert_charrefs=True);self.stack=[];self.hidden=0;self.main=0;self.main_seen=False;self.buf=[];self.buf_size=0;self.rows=[];self.main_rows=[];self.seen=set()
    def flush(self):
        if not self.buf:return
        text="".join(self.buf).strip();self.buf=[];self.buf_size=0
        if len(text)<3:return
        # Word-safe chunks with bounded length; preserve short price/list rows.
        chunks=[];rest=text
        while len(rest)>340 and len(chunks)<40:
            cut=rest.rfind(" ",0,340)
            if cut<1:cut=340
            chunks.append(rest[:cut].strip());rest=rest[cut:].strip()
        if rest:chunks.append(rest[:340])
        target=self.main_rows if self.main else self.rows
        for row in chunks:
            key=(bool(self.main),row)
            if row and key not in self.seen and len(target)<300:
                self.seen.add(key);target.append(row)
    def handle_starttag(self,tag,attrs):
        a=attrs if isinstance(attrs,dict) else dict(attrs)
        hidden=(tag in SKIP or hidden_element(tag,a)
                or a.get("role") in ("navigation","banner","contentinfo","complementary")
                or (self.body_only and tag in ("h1","h2","h3","h4","h5","h6")))
        main=tag=="main" or a.get("role")=="main" or a.get("itemprop")=="articleBody"
        if not self.hidden and (tag in BLOCKS or hidden or main):self.flush()
        if tag in VOID:return
        if len(self.stack)>=MAX_DEPTH:raise ValueError("Dokument ma zbyt wiele zagnieżdżeń.")
        self.stack.append((tag,hidden,main))
        if hidden:self.hidden+=1
        if main:self.main+=1;self.main_seen=True
    def handle_endtag(self,tag):
        if tag in VOID:return
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==tag:
                if not self.hidden and (tag in BLOCKS or self.stack[i][2]):self.flush()
                for _,hidden,main in self.stack[i:]:
                    self.hidden-=int(hidden);self.main-=int(main)
                del self.stack[i:];return
    def handle_data(self,data):
        if self.hidden or len(self.main_rows if self.main else self.rows)>=300:return
        for index,part in enumerate(PARAGRAPH_BREAK.split(data)):
            if index:self.flush()
            if self.buf_size>=MAX_BLOCK:continue
            # A formatting tag creates a text node, not a word boundary.
            # Preserve authored spaces while avoiding indentation-only nodes.
            chunk = INLINE_SPACE.sub(" ", part)
            if chunk.startswith(" ") and (not self.buf or self.buf[-1].endswith(" ")):
                chunk = chunk[1:]
            if chunk:
                chunk = chunk[:MAX_BLOCK-self.buf_size]
                self.buf.append(chunk)
                self.buf_size += len(chunk)
def blocks(raw,limit=96,*,body_only=False):
    if not isinstance(raw,bytes) or len(raw)>2*1024*1024:raise ValueError("Strona przekracza limit odczytu.")
    parser=Collector(body_only);parser.feed(page_charset059.decode(raw, "text/html"));parser.flush()
    rows=parser.main_rows if parser.main_rows else parser.rows
    return rows[:limit]

import unicodedata
def fold(text):
    return "".join(c for c in unicodedata.normalize("NFKD",text.lower().replace("ł","l")) if not unicodedata.combining(c))
STOP={"ile","mam","czy","jest","jaka","jaki","jak","chce","moze","bez","plus","sie","tego","te","to","w","na","i","z","za","o","do","a","od","po","dla"}
def words(q):
    return {t for t in re.findall(r"[a-z0-9]+",fold(q)) if len(t)>=3 and t not in STOP}
def rank_context(rows,question,max_rows=16):
    terms=words(question)
    scores={}
    for i,row in enumerate(rows):
        tokens=set(re.findall(r"[a-z0-9]+",fold(row)))
        score=sum(2 if t in tokens else 1 if len(t)>=4 and any(len(w)>=4 and w[:4]==t[:4] for w in tokens) else 0 for t in terms)
        if score:scores[i]=score
    # Standalone values often sit in neighboring HTML blocks, e.g. price then unit.
    base=dict(scores)
    for i,row in enumerate(rows):
        if re.search(r"\d[\d ,.]*\s*(?:zł|pln|eur|usd|%|km|cm|mm)\b",row,re.I):
            adjacent=max((base.get(j,0) for j in range(max(0,i-3),min(len(rows),i+4))),default=0)
            if adjacent:scores[i]=max(scores.get(i,0),adjacent+1)
    ranked=sorted(scores,key=lambda i:(-scores[i],i))
    selected=set()
    # First retain strongest matches, then labels/values in nearby rows.
    primary=ranked[:max(1,max_rows//2)]
    selected.update(primary)
    for offset in (-1,1,-2,2):
        for i in primary:
            j=i+offset
            if 0<=j<len(rows) and len(selected)<max_rows:selected.add(j)
        if len(selected)>=max_rows:break
    return [(i,rows[i]) for i in sorted(selected)]
