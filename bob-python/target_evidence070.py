"""HOLD: exact inventory-selected symbol section, independently visible body.
No new network authority. No change to legacy first24 capture. Host owns plan,
approved inventory, exact page observation and current scope.
"""
from dataclasses import dataclass
import re,hashlib,hmac
from urllib.parse import urljoin,urlsplit
import evidence_blocks as eb,docs_discovery,public_web,page_charset059,research_stop059
from public_evidence070 import Complete,Capture,require,digest,mac,canonical,TTL_MS
from coordinator070 import HostGoal,evaluate,matches
CAP=2*1024*1024
MAX_SCOPE_ROWS=512
HEAD={'h1','h2','h3','h4','h5','h6'}

@dataclass(frozen=True)
class Target:
    index_root:str
    inventory_sha:str
    name:str
    symbol:str
    url:str
    fragment:str

def literal(symbol,text):
    return bool(re.search(r'(?<![A-Za-z0-9_])'+re.escape(symbol)+r'(?![A-Za-z0-9_])',text))

class ScopeRows(Complete):
    """Reuse strict visible Complete collector; retain only exact scoped rows.
    For fragment targets: structural section, heading, or definition-list dt.
    For document-only inventory targets: exact unique visible symbol heading.
    """
    def __init__(self,target):
        super().__init__();self.target=target;self.active=None;self.markers=0;self.matched=False
        self.heading=None;self.selected=[];self.selected_main=[];self.excess=False;self.tags=0
    def flush(self):
        if not self.buf:return
        text=eb.clean(''.join(self.buf));truncated=self.truncated;self.buf=[];self.buf_size=0;self.truncated=False
        if self.active and not truncated and 3<=len(text)<=340:
            rows=self.selected_main if self.main else self.selected
            if len(rows)>=MAX_SCOPE_ROWS:self.excess=True
            elif text not in rows:rows.append(text)
    def close_scope(self):
        self.flush();self.active=None
    def handle_starttag(self,tag,attrs):
        self.tags+=1
        if not self.tags%128:research_stop059.check()
        require(len(set(k for k,_ in attrs))==len(attrs))
        a=dict(attrs);depth=len(self.stack)
        visible=not self.hidden and tag!='title' and tag not in eb.SKIP and not eb.hidden_element(tag,a) and a.get('role') not in ('navigation','banner','contentinfo','complementary')
        # End a previous heading at any same-or-higher heading, or a previous
        # definition at the next sibling term. Hidden headings also delimit.
        if self.active:
            kind,d,level=self.active
            if kind=='heading' and tag in HEAD and int(tag[1])<=level and depth==d:self.close_scope()
            elif kind=='definition' and tag=='dt' and depth==d:self.close_scope()
        fragment=bool(self.target.fragment and a.get('id')==self.target.fragment)
        if fragment:
            self.markers+=1
            if visible:
                self.close_scope()
                if tag in ('section','article','div','main'):
                    self.active=('tree',depth+1,0);self.matched=True
                elif tag in HEAD:
                    self.active=('heading',depth,int(tag[1]));self.matched=True
                elif tag=='dt' and depth>0 and self.stack[-1][0]=='dl':
                    self.active=('definition',depth,0);self.matched=True
        # For a document-only target, an exact visible heading label is needed.
        # Heading text is metadata and never retained as a proof row.
        if not self.target.fragment and tag in HEAD and visible:
            self.heading={'tag':tag,'depth':depth,'parts':[],'size':0,'valid':True,'hidden':False}
        elif self.heading is not None and (tag in eb.SKIP or eb.hidden_element(tag,a)):
            self.heading['hidden']=True;self.heading['valid']=False
        super().handle_starttag(tag,attrs)
    def handle_data(self,data):
        if self.heading is not None:
            c=self.heading;c['size']+=len(data)
            if c['size']>512:c['valid']=False
            if c['valid']:c['parts'].append(data)
        super().handle_data(data)
    def handle_endtag(self,tag):
        depth=len(self.stack);c=self.heading
        super().handle_endtag(tag);after=len(self.stack)
        if c is not None and (tag==c['tag'] or after<=c['depth']):
            self.heading=None
            if tag==c['tag'] and after==c['depth'] and c['valid'] and literal(self.target.symbol,eb.clean(''.join(c['parts']))):
                self.markers+=1;self.close_scope();self.active=('heading',after,int(tag[1]));self.matched=True
        if self.active:
            kind,d,_=self.active
            if kind=='tree' and after<d or kind in ('heading','definition') and after<d:self.close_scope()
    def result(self):
        self.flush();require(self.matched and self.markers==1 and not self.excess)
        # Main DOM preferred. Reject target outside a document with a main body.
        rows=self.selected_main if self.main_seen else self.selected
        return rows

class ActualBody(eb.Collector):
    """Independent actual reader policy for complete target candidates only.
    Scan entire bounded HTML without retaining unrelated first-N rows.
    """
    def __init__(self,wanted):
        super().__init__(body_only=True);self.wanted=set(wanted);self.actual=set();self.actual_main=set()
    def flush(self):
        if not self.buf:return
        text=''.join(self.buf).strip();truncated=self.truncated;self.buf=[];self.buf_size=0;self.truncated=False
        if len(text)<3:return
        out=self.actual_main if self.main else self.actual
        for row in eb._chunks(text,truncated):
            if row in self.wanted:out.add(row)

def selected_rows(raw,target,criteria):
    require(type(raw)is bytes and 0<len(raw)<=CAP)
    src=page_charset059.decode(raw,'text/html')
    strict=ScopeRows(target);strict.feed(src);strict.close();rows=strict.result()
    require(bool(rows))
    # First independently intersect the complete scoped rows with the actual
    # reader; do not let an omitted/hidden candidate consume a criterion slot.
    reader=public_web.Reader();actual=ActualBody(rows);reader.body=actual
    reader.feed(src);reader.close();reader.finish();actual.flush()
    observed=actual.actual_main if actual.main_seen else actual.actual
    rows=[r for r in rows if r in observed]
    # At most 3 criteria. Preserve up to seven matches each, enough for the
    # existing evaluator's >6 unknown_limited state; don't silently drop a
    # late criterion when another has many matches.
    wanted=set()
    for c in criteria:
        indexes=[i for i,r in enumerate(rows) if matches(r,c) is not None]
        wanted.update(indexes[:7])
    order=sorted(range(len(rows)),key=lambda i:(-int(literal(target.symbol,rows[i])),i))
    for i in order:
        if len(wanted)>=24:break
        wanted.add(i)
    return [rows[i] for i in sorted(wanted)]

