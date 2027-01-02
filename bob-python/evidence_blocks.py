"""Bounded HTML evidence extraction using stdlib parser; never executes markup."""
import re
import page_charset059
from html.parser import HTMLParser
MAX_BLOCK=18000
MAX_DEPTH=1024
INLINE_SPACE=re.compile(r"\s+")
PARAGRAPH_BREAK=re.compile(r"\n\s*\n")
BLOCKS={"div","p","li","section","article","main","h1","h2","h3","h4","h5","h6","ul","ol","table","tr","td","th","dl","dt","dd","pre","blockquote","br","hr","details","summary"}
VOID={"area","base","br","col","embed","hr","img","input","link","meta","param","source","track","wbr"}
SKIP={"head","script","style","noscript","template","svg","iframe","nav","footer","aside","header","form"}
def clean(s):return " ".join(s.split())
def hidden_element(tag, attrs):
    """Shared by the link, metadata and body readers (no CSS engine)."""
    return (tag in {"script","style","noscript","template","svg","iframe"}
            # Closed dialog content is inactive in a static HTML capture. The
            # boolean open attribute is tested by presence, not its value.
            or (tag == "dialog" and "open" not in attrs)
            or "hidden" in attrs
            or str(attrs.get("aria-hidden","")).strip().lower()=="true"
            or bool(re.search(r"(?:display\s*:\s*none|visibility\s*:\s*hidden)", attrs.get("style") or "", re.I)))


# Soft wrapping must not turn a suffix of "1 024 GB" or "− 4 °C" into a
# separate number that the follow-up citation checker can then confirm.
_UNIT = re.compile(
    r"(?:[kmgt]?i?b|[kmgt]?hz|fps|ms|s|kg|g|km|cm|mm|m|zł|pln|eur|usd|"
    r"stopni(?:e|a)?|sekund(?:a|y)?|procent(?:y|ów)?)(?!\w)", re.I)
_SIGN = re.compile(r"(?:[-+−±∓~≈<>≤≥–—€$£]|(?<!\w)(?:minus|plus))$", re.I)
_RATE = re.compile(r"[0-9] ?[a-zA-Z]{0,6}(?: ?[/⁄∕])?$")


def _quantity_gap(text, at):
    """True for a space inside a quantity, range or rate after whitespace folding."""
    if at < 1 or at + 1 >= len(text):
        return False
    a, b = text[at-1], text[at+1]
    if a.isdecimal() and (b.isdecimal() or b in "-–—%‰‱°€$£" or _UNIT.match(text, at+1)):
        return True
    if b.isdecimal() and _SIGN.search(text[max(0, at-12):at]):
        return True
    if a in "/⁄∕" or b in "/⁄∕":
        return bool(_RATE.search(text[max(0, at-16):at]))
    return a == "°" and b in "CF"


def _chunks(text, truncated):
    start = 0
    for _ in range(41):
        if start >= len(text):
            break
        end = min(start + 340, len(text))
        if end < len(text) or truncated:
            space = text.rfind(" ", start, end)
            cut = space
            while cut > start and _quantity_gap(text, cut):
                cut = text.rfind(" ", start, cut)
            if cut > start:
                end = cut
            elif end >= len(text):
                break  # The last token was cut by the block budget.
            elif space > start or text[end-1].isdecimal() or text[end].isdecimal():
                # No complete quantity fits. Omit it rather than invent a suffix.
                end = text.find(" ", end)
                while end >= 0 and _quantity_gap(text, end):
                    end = text.find(" ", end+1)
                if end < 0:
                    break
                start = end+1
                continue
        yield text[start:end]
        start = end + int(end < len(text) and text[end] == " ")


class Collector(HTMLParser):
    def __init__(self,body_only=False):
        self.body_only=body_only
        self.truncated=False
        super().__init__(convert_charrefs=True);self.stack=[];self.hidden=0;self.main=0;self.main_seen=False;self.buf=[];self.buf_size=0;self.rows=[];self.main_rows=[];self.seen=set()
    def flush(self):
        if not self.buf:return
        text="".join(self.buf).strip();self.buf=[];self.buf_size=0
        truncated, self.truncated = self.truncated, False
        if len(text)<3:return
        target=self.main_rows if self.main else self.rows
        for row in _chunks(text, truncated):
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
            if self.truncated:continue
            # A formatting tag creates a text node, not a word boundary.
            # Preserve authored spaces while avoiding indentation-only nodes.
            chunk = INLINE_SPACE.sub(" ", part)
            if chunk.startswith(" ") and (not self.buf or self.buf[-1].endswith(" ")):
                chunk = chunk[1:]
            if chunk:
                self.truncated = len(chunk) > MAX_BLOCK-self.buf_size
                chunk = chunk[:MAX_BLOCK-self.buf_size]
                if chunk:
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
