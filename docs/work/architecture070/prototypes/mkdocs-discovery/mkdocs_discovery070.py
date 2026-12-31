"""HOLD: static MkDocs index locator, no app/model dispatch and no JS execution.

Publisher is trusted host configuration and explicitly bound to an accepted plan.
Index text is never evidence, only exact current HTML capture is evidence.
"""
from dataclasses import dataclass
import http.client,json,re,time
from urllib.parse import urlsplit,urljoin,unquote
import public_web,research_stop059,research
from public_discovery070 import Discovery,plan_record,choose
from public_evidence070 import require,digest
CAP=2*1024*1024
MAX_ROWS=10000
MAX_DEPTH=16
MAX_TITLE=512
MAX_TEXT=32000
@dataclass(frozen=True)
class Publisher:
    root:str
    index:str
# Only tested fixture root is configured; real live endpoint remains unverified.
PUBLISHERS={'mkdocs':Publisher('https://www.mkdocs.org/','https://www.mkdocs.org/search/search_index.json')}

def valid_publisher(pub):
    require(type(pub) is Publisher and pub.root.endswith('/'))
    require(public_web.validate(pub.root)[0]==public_web.validate(pub.index)[0] and pub.index==pub.root+'search/search_index.json')
    return pub

def fetch(pub):
    pub=valid_publisher(pub);host,path=public_web.validate(pub.index)
    research_stop059.check();public_web.check_cooldown(host)
    conn=public_web.PinnedHTTPS(host,public_web.pinned_ip(host),12)
    try:
        conn.request('GET',path,headers={'Accept':'application/json','Accept-Encoding':'identity','Connection':'close','User-Agent':'BobAI/official-docs-index'})
        r=conn.getresponse()
        if r.status==429:public_web.record_rate_limit(host,r.getheader('Retry-After'))
        # No redirects or retry; exact reviewed index only.
        if r.status!=200:raise public_web.HttpError(r.status)
        require(r.getheader('Content-Encoding','identity').lower()=='identity' and r.getheader('Content-Type','').split(';',1)[0].strip().lower()=='application/json')
        return public_web.read_body(r,CAP,time.monotonic()+12)
    finally:conn.close()

def _depth(raw):
    # Preflight JSON lexical nesting before decoder; string escapes do not
    # create structural depth. Syntax validity still checked by actual parser.
    depth=0;quoted=False;escaped=False
    for i,b in enumerate(raw):
        if not i%32768:research_stop059.check()
        if quoted:
            if escaped:escaped=False
            elif b==92:escaped=True
            elif b==34:quoted=False
        elif b==34:quoted=True
        elif b in (91,123):
            depth+=1;require(depth<=MAX_DEPTH)
        elif b in (93,125):
            depth-=1;require(depth>=0)
    require(depth==0 and not quoted)

def _unique(pairs):
    out={}
    for k,v in pairs:
        require(k not in out);out[k]=v
    return out

def target(pub,location):
    pub=valid_publisher(pub)
    require(type(location) is str and len(location)<=512 and location.isascii() and not re.search(r'[\x00-\x20\x7f\\]',location))
    u=urlsplit(location)
    require(not u.scheme and not u.netloc and not u.query and '?' not in location and not location.startswith('/'))
    decoded=unquote(u.path,errors='strict')
    require(not any(x in ('.','..') for x in decoded.split('/')) and not re.search(r'[\\?#]|%[0-9A-Fa-f]{2}',decoded))
    # Section anchors are merely locators; strip without ever sending them.
    require(not u.fragment or re.fullmatch(r'[A-Za-z0-9_.-]{1,160}',u.fragment))
    url=urljoin(pub.root,u.path)
    h,path=public_web.validate(url)
    require(h==public_web.validate(pub.root)[0] and url.startswith(pub.root) and (path.endswith('/') or path.endswith('.html')))
    require(url!=pub.index)
    return url

def parse(pub,raw,limit=MAX_ROWS):
    pub=valid_publisher(pub);require(type(raw) is bytes and 0<len(raw)<=CAP and type(limit) is int and 1<=limit<=MAX_ROWS)
    _depth(raw)
    def invalid(_):raise ValueError('Non-JSON constant')
    try:d=json.loads(raw.decode('utf-8'),object_pairs_hook=_unique,parse_constant=invalid)
    except (UnicodeError,RecursionError):raise ValueError('Invalid index')
    require(type(d) is dict and type(d.get('docs')) is list and len(d['docs'])<=limit)
    out=[]
    for i,row in enumerate(d['docs']):
        if not i%128:research_stop059.check()
        if type(row) is not dict or type(row.get('title')) is not str or type(row.get('text')) is not str:continue
        title,text=row['title'],row['text']
        if not 0<len(title)<=MAX_TITLE or len(text)>MAX_TEXT:continue
        try:url=target(pub,row.get('location'))
        except (ValueError,TypeError):continue
        out.append((url,title,text))
    return out

def rank(rows,question,query,limit=3):
    terms=research._terms(query)-{'mkdocs','documentation','dokumentacja'}
    symbols={x.lower() for x in re.findall(r'(?<![\w])(?:[A-Za-z][A-Za-z0-9]*(?:[._][A-Za-z0-9_]+)+|[A-Za-z]+[A-Z][A-Za-z0-9]*|[A-Za-z]+[0-9][A-Za-z0-9]*)',question)}
    best={}
    for i,(url,title,body) in enumerate(rows):
        if not i%128:research_stop059.check()
        # Literal words only, no JS evaluation, no model authority.
        tw=set(re.findall(r'[a-z0-9_]+',public_web.fold(title)))
        bw=set(re.findall(r'[a-z0-9_]+',public_web.fold(body)))
        topic=terms&tw;context=terms&bw
        exact=any(x in tw or x in bw for x in symbols)
        if not exact and not topic and len(context)<2:continue
        score=100*int(any(x in tw for x in symbols))+60*int(exact)+8*len(topic)+2*len(context)
        if score>best.get(url,(0,''))[0]:best[url]=(score,title)
    return [{'url':u,'label':v[1],'snippet':''} for u,v in sorted(best.items(),key=lambda x:(-x[1][0],x[0]))[:limit]]

class MkDocsDiscovery(Discovery):
    def __init__(self,key,plan,active,publisher_id,*,enabled=False,now=lambda:int(time.time()*1000)):
        super().__init__(key,plan,active,enabled=enabled,now=now)
        require(type(publisher_id) is str and publisher_id in PUBLISHERS)
        self.publisher=valid_publisher(PUBLISHERS[publisher_id]);self.publisher_id=publisher_id
        self.sha=digest({'plan':self.rec,'publisher':{'id':publisher_id,'root':self.publisher.root,'index':self.publisher.index}})
    def current(self):
        require(PUBLISHERS.get(self.publisher_id)==self.publisher and self.active(self.sha) is True and self.rec==plan_record(self.plan))
        research_stop059.check()
    def _run(self,progress,cancelled):
        self.busy=True
        try:
            with research_stop059.observe(lambda _:None,lambda:cancelled() or self.active(self.sha) is not True):
                research_stop059.begin();self.current()
                if not self.providers:
                    self.providers.append('official_mkdocs_index')
                    try:
                        raw=fetch(self.publisher);self.current()
                        rows=parse(self.publisher,raw)
                        result={'links':rank(rows,self.plan.question,self.plan.query)}
                        self.candidates=choose(result,allowed_roots=(self.publisher.root,))
                    except (ValueError,OSError,TimeoutError,http.client.HTTPException):
                        self.current()
                for url in self.candidates:self.capture(url,progress)
                self.current();self.finished=True
                return self.view()
        except research_stop059.Cancelled:
            require(self.active(self.sha) is True);return self.view()
        finally:self.busy=False
