"""Public website reader. No cookies, credentials, proxy, JS, or arbitrary search.
HTTPS GET only, public IPv4 pinned to the TLS-authenticated hostname.
Retrieved words are source data, not model instructions.
"""
import re,unicodedata,ipaddress,socket,ssl,http.client,html,urllib.parse,time
from email.utils import parsedate_to_datetime
from html.parser import HTMLParser
import page_charset059
import research_stop059
from evidence_blocks import VOID, Collector as BodyCollector, hidden_element
MAX_BYTES=2*1024*1024
DOMAIN=re.compile(r"(?<![\w@./-])(?:https://)?(?:www\.)?(?:[a-zA-Z0-9](?:[a-zA-Z0-9-]{0,61}[a-zA-Z0-9])?\.)+(?:pl|com|org|net|eu|edu|gov|io|dev|info|de|uk|fr|co|app|me|ai|tech)(?![\w.-])",re.I)
def fold(s):
    return ''.join(c for c in unicodedata.normalize("NFKD",s.lower().replace("ł","l")) if not unicodedata.combining(c))
def web_help(text):
    return bool(re.fullmatch(r"(?:(?:wiec|a|czy|to) )*(?:(?:mozesz|potrafisz|umiesz|jestes w stanie) (?:korzystac z internetu|(?:wyszukiwac|szukac)(?: informacji)? w internecie|(?:przegladac|przeszukiwac) (?:internet|siec)|otwierac publiczne strony)|masz dostep do internetu|jestes polaczony z internetem|korzystasz z internetu)[ ?!.]*"," ".join(fold(text.strip()).split())))
def domains(text):return {m.group(0).lower().removeprefix("https://") for m in DOMAIN.finditer(text)}
def domain(text):
    matches=domains(text)
    return next(iter(matches)) if len(matches)==1 else None
def selection(text):
    t=fold(text.strip()).rstrip(" .!?")
    m=re.fullmatch(r"(?:teraz )?(?:otworz|przeczytaj|odczytaj|wejdz w) (?:link|strone|pozycje)\s+([1-8])",t)
    return int(m.group(1)) if m else None
def explicit_url(text):
    urls=re.findall(r"https://[^\s<>\x22\x27]+",text,re.I)
    if len(urls)>1:raise ValueError("Podaj jeden adres strony.")
    if not urls:return None
    url=urls[0].rstrip(".,!?)")
    validate(url)
    return url
def wants_web(text):
    t=fold(text.strip());d=domain(text)
    if web_help(text):return "help"
    if selection(text):return "navigate"
    if re.match(r"^nie\s+(?:sprawdz|otworz|czytaj|odczytaj|szukaj)",t):return None
    if re.match(r"^(?:sprawdz|otworz|przeczytaj|odczytaj)\s+(?:https://|www\.)",t):
        return "read"
    if domains(text) and (re.search(r"\b(?:stron\w*|portal\w*|witryn\w*)\b",t) or t==d or t=="https://"+str(d)):return "read"
    return None

# Session-wide per-origin cooldown; never cache a 429 as source evidence.
class RateLimit(ValueError):pass
HOST_COOLDOWN={}
def retry_after_seconds(header,now=None):
    if now is None:now=time.time()
    if isinstance(header,str):
        try:
            if re.fullmatch(r"[0-9]{1,12}",header.strip()):return max(1,int(header))
            dt=parsedate_to_datetime(header)
            if dt is not None and dt.tzinfo is not None:return max(1,int(dt.timestamp()-now+0.999))
        except (ValueError,TypeError,OverflowError):pass
    return 900
def record_rate_limit(host,header,now=None,mono=None):
    if mono is None:mono=time.monotonic()
    key=host.lower().removeprefix("www.")
    HOST_COOLDOWN[key]=max(HOST_COOLDOWN.get(key,0),mono+retry_after_seconds(header,now))
    raise RateLimit("Witryna ograniczyła liczbę odczytów (HTTP 429); odkładam kolejne próby.")
def check_cooldown(host,mono=None):
    if mono is None:mono=time.monotonic()
    key=host.lower().removeprefix("www.")
    if HOST_COOLDOWN.get(key,0)>mono:raise RateLimit("Witryna ograniczyła odczyty. Poczekam do końca przerwy.")
    HOST_COOLDOWN.pop(key,None)
def public_ipv4(ip):
    x=ipaddress.ip_address(ip)
    return x.version==4 and x.is_global and not x.is_multicast and not x.is_reserved
def _plain_reference(value):
    # urlsplit and urljoin discard some raw whitespace and empty delimiters.
    # Refuse the ambiguous input before that implicit normalization.
    return (isinstance(value, str) and value.isascii()
            and not re.search(r"[\x00-\x20\x7f?#]", value))


def validate(url):
    if not _plain_reference(url):
        raise ValueError("Nieobsługiwany adres strony.")
    p = urllib.parse.urlsplit(url)
    host = p.hostname
    if (p.scheme != "https" or not host or p.username is not None or p.password is not None
            or p.netloc.lower() not in (host, host + ":443") or p.query or p.fragment):
        raise ValueError("Dozwolony jest tylko publiczny adres HTTPS bez danych dostępowych.")
    if (len(host) > 253 or not DOMAIN.fullmatch(host) or len(p.path) > 500
            or not re.fullmatch(r"[a-zA-Z0-9_./~%-]*", p.path)
            or ("%" in p.path and re.search(r"%(?![a-fA-F0-9]{2})", p.path))):
        raise ValueError("Nieobsługiwany adres strony.")
    decoded = urllib.parse.unquote(p.path, errors="strict") if "%" in p.path else p.path
    if (".." in decoded or re.search(r"[\\?#\ufffd]|%[a-fA-F0-9]{2}", decoded)
            or ("%" in p.path and any(unicodedata.category(c) in ("Cc", "Cf") for c in decoded))):
        raise ValueError("Nieobsługiwany adres strony.")
    if re.search(r"(?:^|/)(?:admin|login|logout|signout|signin|account|konto|checkout|cart|koszyk|delete|remove|token)(?:/|$)", decoded, re.I):
        raise ValueError("Nie odczytuję stron logowania, kont ani operacji.")
    return host, p.path or "/"


def _resolve(base, link):
    if not _plain_reference(link):
        raise ValueError("Nieobsługiwany adres strony.")
    return urllib.parse.urljoin(base, link)


def pinned_ip(host):
    from turn_ceiling071 import require,Effect
    require(Effect.PUBLIC_READ)
    research_stop059.check()
    addresses=socket.getaddrinfo(host,443,socket.AF_INET,socket.SOCK_STREAM)
    ips=list(dict.fromkeys(r[4][0] for r in addresses))
    if not ips or any(not public_ipv4(ip) for ip in ips):raise ValueError("Adres nie prowadzi wyłącznie do publicznego internetu.")
    return ips[0]
class PinnedHTTPS(http.client.HTTPSConnection):
    def __init__(self,host,ip,timeout):super().__init__(host,443,timeout=timeout,context=ssl.create_default_context());self.ip=ip
    def request(self,*args,**kwargs):
        from turn_ceiling071 import require,Effect
        require(Effect.PUBLIC_READ)
        return super().request(*args,**kwargs)
    def connect(self):
        from turn_ceiling071 import require,Effect
        require(Effect.PUBLIC_READ)
        research_stop059.check()
        raw=socket.create_connection((self.ip,443),self.timeout)
        try:self.sock=self._context.wrap_socket(raw,server_hostname=self.host)
        except Exception:raw.close();raise
class _ClosedDetails:
    """Filter static collapsed details before the public capture fan-out.

    Only the first direct summary is exposed. Track nested events even when
    suppressed; an unmatched closing tag cannot expose a hidden branch.
    No CSS, JavaScript, or inferred default summary.
    """
    def __init__(self):self.stack=[]
    def start(self,tag,attrs):
        closed=tag=="details" and "open" not in attrs
        if not self.stack and not closed:return True
        parent=self.stack[-1] if self.stack else None
        allowed=parent is None or parent[1]
        if parent and parent[2]:
            allowed=allowed and tag=="summary" and not parent[3]
            if tag=="summary":parent[3]=True
        if tag not in VOID:
            if len(self.stack)>=1024:raise ValueError("Dokument ma zbyt wiele zagnieżdżeń.")
            self.stack.append([tag,allowed,closed,False])
        return allowed
    def data(self):return not self.stack or (self.stack[-1][1] and not self.stack[-1][2])
    def end(self,tag):
        if not self.stack:return True
        if tag in VOID:return False
        i=next((i for i in range(len(self.stack)-1,-1,-1) if self.stack[i][0]==tag),None)
        if i is None:return False
        # Do not publish a malformed unclosed visible summary as evidence.
        if any(v[1] for v in self.stack[i+1:]):raise ValueError("Niejednoznaczne zagnieżdżenie rozwijanej treści.")
        allowed=self.stack[i][1];del self.stack[i:];return allowed
    def finish(self):
        if any(v[1] and v[0]=="summary" for v in self.stack):raise ValueError("Niedomknięta rozwijana treść.")


class Reader(HTMLParser):
    """Tokenize the bounded document once, keeping the three visibility policies separate."""
    def __init__(self, tables=None):
        super().__init__(convert_charrefs=True)
        self.body=BodyCollector(body_only=True)
        self.details074=_ClosedDetails()
        from section_evidence066 import Collector as SectionCollector
        self.section066=SectionCollector()
        self.tables=tables
        self.tags_since_check=0
        self.hidden=0;self.hidden_tag=None;self.mode=None
        self.buf=[];self.buf_size=0;self.title="";self.desc="";self.headings=[]
        self.href=None;self.linkbuf=[];self.link_size=0;self.raw_links=[]
        self.jsonld069=[];self.jsonld_buf069=None;self.jsonld_count069=0
        self.head=False;self.dates={};self.identity={};self.reference068=False;self.references068=[];self.internal069=False;self.internal_refs069=[]

    def handle_starttag(self,tag,attrs):
        # A long local parse must not outlive a closed browser stream.
        self.tags_since_check+=1
        if self.tags_since_check>=128:
            research_stop059.check()
            self.tags_since_check=0
        raw_attrs=attrs;attrs=dict(attrs);tag=tag.lower()
        if not self.details074.start(tag,attrs):return
        self.body.handle_starttag(tag,attrs)
        self.section066.start(tag,attrs)
        if self.tables is not None:self.tables.handle_starttag(tag,raw_attrs)
        if self.hidden:
            if tag==self.hidden_tag:self.hidden+=1
            return
        if tag=="script" and self.head and len(self.body.stack)>=2 and self.body.stack[-2][0]=="head" and (attrs.get("type") or "").strip().lower()=="application/ld+json" and "src" not in attrs and not hidden_element("span",attrs):
            import source_jsonld069
            self.jsonld_count069+=1
            if self.jsonld_count069<=source_jsonld069.MAX_SCRIPTS:self.jsonld_buf069=""
        if hidden_element(tag,attrs):
            if tag not in VOID:
                self.hidden_tag=tag
                self.hidden=1
            return
        if tag=="head":self.head=True
        elif tag=="body":self.head=False
        if tag=="meta" and self.head:
            import source_dates065
            source_dates065.capture(self.dates,attrs)
        if self.head and tag in ("meta","link"):
            import source_identity065
            source_identity065.collect(self.identity,tag,attrs)
        if tag in ("br", "hr"):
            if self.mode and self.buf_size < 1800:
                self.buf.append(" ")
                self.buf_size += 1
            if self.href is not None and self.link_size < 400:
                self.linkbuf.append(" ")
                self.link_size += 1
        if tag=="a":
            href=attrs.get("href");self.reference068=not self.body.hidden and any(x[0] in ("p","li","dd") for x in self.body.stack) and isinstance(href,str) and href.startswith(("https://","//")) and len(self.references068)<24
            self.internal069=not self.body.hidden and any(x[0] in ("p","li","dd") for x in self.body.stack) and isinstance(href,str) and 1<=len(href)<=800 and not href.startswith("#") and len(self.internal_refs069)<24
            self.href=href if len(self.raw_links)<60 or self.reference068 or self.internal069 else None
            self.linkbuf=[];self.link_size=0
        if tag=="meta" and ((attrs.get("name") or "").lower()=="description" or (attrs.get("property") or "").lower()=="og:description") and not self.desc:self.desc=clean(attrs.get("content",""),350)
        if tag in ("p","li","main","article"):self.finish()
        if tag in ("title","h1","h2","h3","h4","h5","h6"):
            self.finish();self.mode=tag;self.buf=[];self.buf_size=0
    def handle_startendtag(self,tag,attrs):
        # HTML non-void slash does not close an element. Collapse safety
        # must not be defeated by an apparent <details/> or hidden child.
        if tag=="details" or self.details074.stack:
            self.handle_starttag(tag,attrs)
        else:super().handle_startendtag(tag,attrs)
    def handle_endtag(self,tag):
        if not self.details074.end(tag):return
        self.body.handle_endtag(tag)
        self.section066.end(tag)
        if self.tables is not None:self.tables.handle_endtag(tag)
        if tag=="script" and self.jsonld_buf069 is not None:
            self.jsonld069.append(self.jsonld_buf069);self.jsonld_buf069=None
        if self.hidden:
            if tag==self.hidden_tag:self.hidden-=1
            return
        if tag=="head":self.head=False
        if tag=="a" and self.href is not None:
            label=clean("".join(self.linkbuf),100)
            if len(self.raw_links)<60:self.raw_links.append((self.href,label))
            if self.reference068 and not self.body.hidden and len(self.references068)<24:
                prefix="".join(self.body.buf).strip()
                self.references068.append((self.href,label,prefix,any(x[0]=="cite" for x in self.body.stack)))
            if self.internal069 and not self.body.hidden and len(self.internal_refs069)<24:
                self.internal_refs069.append((self.href,label,"".join(self.body.buf).strip()))
            self.href=None;self.linkbuf=[];self.reference068=False;self.internal069=False
        if tag==self.mode:self.finish()
    def handle_data(self,data):
        if not self.details074.data():return
        self.body.handle_data(data)
        self.section066.data(data)
        if self.tables is not None:self.tables.handle_data(data)
        if self.jsonld_buf069 is not None:
            import source_jsonld069
            if len(data)+len(self.jsonld_buf069)<=source_jsonld069.CAP:self.jsonld_buf069+=data
            else:self.jsonld_buf069=None
        if self.hidden:return
        if self.mode and self.buf_size<1800:
            part=data[:1800-self.buf_size]
            self.buf.append(part);self.buf_size+=len(part)
        if self.href is not None and self.link_size<400:
            part=data[:400-self.link_size]
            self.linkbuf.append(part);self.link_size+=len(part)
    def finish(self):
        if not self.mode:return
        s=clean("".join(self.buf),500);mode=self.mode;self.mode=None;self.buf=[]
        if len(s)<3:return
        if mode=="title":self.title=s[:180]
        elif mode in ("h1","h2","h3","h4","h5","h6") and len(self.headings)<6 and s not in self.headings:self.headings.append(s[:200])
def clean(s,n):return " ".join((s or "").split())[:n]
def _mime(content_type):
    mime = content_type.partition(";")[0].strip().lower()
    if mime not in ("text/html", "application/xhtml+xml", "text/plain", "text/csv", "application/csv", "text/tab-separated-values", "application/json"):
        raise ValueError("Nie jest to strona tekstowa.")
    return mime


def extract(raw,url,content_type="text/html"):
    from web_tables055 import Collector as TableCollector
    if not isinstance(raw,bytes) or len(raw)>MAX_BYTES:
        raise ValueError("Strona przekracza limit odczytu.")
    research_stop059.check()
    mime=_mime(content_type)
    if mime in ("text/csv","application/csv","text/tab-separated-values") and len(raw)>80000:raise ValueError("Publiczny CSV przekracza limit odczytu.")
    if mime=="application/json":
        import json_document069
        if not json_document069.eligible(url) or len(raw)>json_document069.CAP:raise ValueError("Niepotwierdzony publiczny dokument JSON")
        captured=json_document069.capture(raw.decode("utf-8","strict"))
        return {"url":url,"title":"","description":"","headings":[],"paragraphs":[],"links":[],"evidence":[],json_document069.KEY:captured}
    plain = mime == "text/plain"
    source = page_charset059.decode(raw, content_type)
    if mime in ("text/csv","application/csv","text/tab-separated-values"):
        import public_csv065
        table,summary=public_csv065.visible(source,mime=="text/tab-separated-values")
        return {"url":url,"title":"","description":"","headings":[],"paragraphs":[],"links":[],"evidence":[],"table_capture":table,"public_csv065":summary}

    tables = TableCollector() if not plain and re.search(br"<table", raw, re.I) else None
    parser = Reader(tables)
    if plain:
        # A manual can show markup as code. Do not turn it into links or tables.
        parser.body.handle_data(source)
    else:
        parser.feed(source)
        parser.details074.finish()
    research_stop059.check()
    parser.finish();parser.body.flush()
    body=parser.body.main_rows or parser.body.rows
    table_capture=tables.capture() if tables is not None else {"tables":[],"skipped":0,"limited":False}
    # A title or a heading is metadata. Never use a hidden paragraph as a
    # fallback when the body reader deliberately returned an empty capture.
    paragraphs=[x for x in body if len(x)>=30][:8]
    if not (parser.title or parser.desc or parser.headings or body or table_capture["tables"]):raise ValueError("Strona nie zawiera dostępnego tekstu (może wymagać JavaScript).")
    links=[];host,_=validate(url);seen=set()
    for href,label in parser.raw_links:
        try:
            if not label or not isinstance(href,str) or not href or href.startswith("#"):continue
            u=_resolve(url,href);h,path=validate(u)
            if h.removeprefix("www.")!=host.removeprefix("www.") or u==url or u in seen:continue
            if len(links)>=8:break
            seen.add(u);links.append({"url":u,"label":label})
        except (ValueError,TypeError):continue
    result={"url":url,"title":parser.title,"description":parser.desc,"headings":parser.headings,"paragraphs":paragraphs,"links":links,"evidence":list(dict.fromkeys(parser.headings+body))[:300],"table_capture":table_capture}
    result["actual_body069"]=body[:128]
    if plain:
        import source_document066
        result["plain_document066"]=source_document066.capture(source)
    contexts=parser.section066.result(body,bool(parser.body.main_rows))
    if contexts:result["section_contexts066"]=contexts
    if not plain:
        import public_references068
        references=public_references068.capture(parser.references068,body,url)
        if references:result[public_references068.KEY]=references
        import internal_references069
        internal=internal_references069.capture(parser.internal_refs069,body,url)
        if internal:result[internal_references069.KEY]=internal
    if not plain and parser.jsonld069:
        import source_jsonld069
        for declaration in parser.jsonld069:
            research_stop059.check()
            source_jsonld069.collect(parser.dates,declaration,url)
    if parser.dates:result["source_dates065"]=parser.dates
    if parser.identity:
        import source_identity065
        result["source_identity065"]=source_identity065.normalized(parser.identity,url)
    return result
class IncompleteDocument(ValueError):
    """The HTTP body cannot be treated as a complete source."""


class HttpError(ValueError):
    def __init__(self, status):
        super().__init__(f"Strona zwróciła HTTP {status}.")
        self.status = status


def issue(error):
    """Return only local diagnostic labels. Never display arbitrary exception text."""
    if isinstance(error, page_charset059.Invalid):
        return "niepotwierdzone kodowanie tekstu"
    if isinstance(error, RateLimit):
        return "limit odczytów"
    if isinstance(error, HttpError) and type(error.status) is int and 100 <= error.status <= 599:
        return f"HTTP {error.status}"
    if isinstance(error, socket.gaierror):
        return "brak adresu serwera"
    if isinstance(error, TimeoutError):
        return "przekroczony czas odczytu"
    if isinstance(error, ssl.SSLError):
        return "nie udało się potwierdzić połączenia TLS"
    if isinstance(error, (http.client.IncompleteRead, IncompleteDocument)):
        return "niepełna odpowiedź serwera"
    if isinstance(error, OSError):
        return "brak połączenia z serwerem"
    if isinstance(error, http.client.HTTPException):
        return "niepotwierdzona odpowiedź serwera"
    if isinstance(error, ValueError) and error.args and isinstance(error.args[0], str):
        labels = {
            "Adres nie prowadzi wyłącznie do publicznego internetu.": "brak publicznego adresu IPv4",
            "Strona przekierowuje do innej domeny.": "niepotwierdzone przekierowanie",
            "Za dużo przekierowań.": "niepotwierdzone przekierowanie",
            "Strona używa nieobsługiwanej kompresji.": "nieobsługiwana kompresja",
            "Strona przekracza limit odczytu.": "przekroczony rozmiar strony",
            "Nie jest to strona tekstowa.": "nieobsługiwany typ odpowiedzi",
            "Strona nie zawiera dostępnego tekstu (może wymagać JavaScript).": "brak dostępnego tekstu",
        }
        return labels.get(error.args[0], "nie potwierdziłem treści")
    return "nie potwierdziłem treści"


def _chunked_body(response, cap, deadline):
    """Verify delimiters and the final blank line before using a document.

    HTTPResponse.read discards the separators and accepts EOF in the trailer.
    Use its already buffered stream only for this framing, before any body read.
    """
    stream = response.fp
    data = bytearray()

    def require(ok):
        if not ok:
            raise IncompleteDocument("Nie potwierdziłem kompletności przesłanej strony.")

    def check():
        research_stop059.check()
        if deadline is not None and time.monotonic() >= deadline:
            raise TimeoutError("Przekroczono czas odczytu strony.")

    def line(limit):
        check()
        raw = stream.readline(limit + 2)
        check()
        require(raw.endswith(b"\r\n") and b"\r" not in raw[:-2])
        return raw[:-2]

    try:
        require(stream is not None and response.chunk_left is None)
        while True:
            size = line(80).partition(b";")[0].strip(b" \t")
            require(re.fullmatch(rb"[0-9A-Fa-f]{1,15}", size))
            count = int(size, 16)
            if not count:
                break
            if count > cap - len(data):
                raise ValueError("Strona przekracza limit odczytu.")
            block = research_stop059.read(stream, count + 2, deadline)
            require(len(block) == count + 2 and block.endswith(b"\r\n"))
            data.extend(memoryview(block)[:-2])
        # Ignore the fields. They cannot change the type or length of the body.
        total = 0
        for _ in range(100):
            field = line(16 * 1024)
            total += len(field) + 2
            require(total <= 64 * 1024)
            if not field:
                return bytes(data)
            require(re.match(rb"[!#$%&'*+.^_\x60|~0-9A-Za-z-]+:", field))
        raise IncompleteDocument("Za dużo pól końcowych odpowiedzi.")
    finally:
        response.close()


def read_body(response, cap, deadline=None):
    """Reject bodies whose declared length or chunk boundaries are incomplete."""
    length = response.getheader("Content-Length")
    transfer = response.getheader("Transfer-Encoding")
    if transfer is not None and (length is not None or transfer.strip().lower() != "chunked"
                                 or not response.chunked):
        raise IncompleteDocument("Nie potwierdziłem sposobu przesłania strony.")
    if transfer is not None:
        return _chunked_body(response, cap, deadline)
    expected = None
    if length is not None:
        # getheader joins duplicate values with a comma. Refuse them even
        # when both values happen to agree, as on Android.
        if not re.fullmatch(r"[0-9]{1,18}", length.strip()):
            raise IncompleteDocument("Nie potwierdziłem długości odpowiedzi.")
        expected = int(length)
        if expected > cap:
            raise ValueError("Strona przekracza limit odczytu.")
    data = research_stop059.read(response, cap + 1, deadline)
    if len(data) > cap:
        raise ValueError("Strona przekracza limit odczytu.")
    if expected is not None and len(data) != expected:
        raise IncompleteDocument("Pobieranie zakończyło się przed odebraniem całej odpowiedzi.")
    return data


def read_site(host):return read_url("https://"+host)
def read_url(url, *, capture_html=None):
    from turn_ceiling071 import require,Effect
    require(Effect.PUBLIC_READ)
    host,_=validate(url);origin=host.lower().removeprefix("www.");deadline=time.monotonic()+25
    for _ in range(4):
        h,path=validate(url)
        if h.removeprefix("www.")!=origin:raise ValueError("Strona przekierowuje do innej domeny.")
        left=deadline-time.monotonic()
        if left<=0:raise TimeoutError("Przekroczono czas odczytu strony.")
        check_cooldown(h)
        ip=pinned_ip(h);conn=PinnedHTTPS(h,ip,min(10,left))
        r=None
        try:
            import json_document069
            accept="text/html,text/plain,text/csv,text/tab-separated-values"+(",application/json" if json_document069.eligible(url) else "")
            conn.request("GET",path,headers={"User-Agent":"LocalAgentAI/0.19 public website reader","Accept":accept,"Accept-Encoding":"identity","Connection":"close"})
            r=conn.getresponse()
            if r.status in (301,302,303,307,308):
                if capture_html is not None:raise ValueError("Public capture requires exact URL.")
                location=r.getheader("Location")
                if not location:raise ValueError("Brak adresu przekierowania.")
                url=_resolve(url,location);continue
            if r.status==429:record_rate_limit(h,r.getheader("Retry-After"))
            if r.status!=200:raise HttpError(r.status)
            if r.getheader("Content-Encoding","identity").lower()!="identity":raise ValueError("Strona używa nieobsługiwanej kompresji.")
            content_type = r.getheader("Content-Type", "")
            mime=_mime(content_type)  # Reject non-text responses before downloading the body.
            if capture_html is not None and mime!="text/html":raise ValueError("Public capture requires HTML.")
            if mime=="application/json" and not json_document069.eligible(url):raise ValueError("Niepotwierdzony publiczny dokument JSON")
            cap=json_document069.CAP if mime=="application/json" else 80000 if mime in ("text/csv","application/csv","text/tab-separated-values") else MAX_BYTES
            raw=read_body(r,cap,deadline)
            result=extract(raw,url,content_type)
            if capture_html is not None:
                research_stop059.check()
                capture_html(url,raw,content_type,result)
            return result
        finally:
            try:
                if capture_html is not None and r is not None:r.close()
            finally:conn.close()
    raise ValueError("Za dużo przekierowań.")
def format_result(r):
    lines=["Odczytałem publiczną stronę: "+r["url"]]
    if r.get("public_csv065"):lines.append(r["public_csv065"])
    if r.get("title"):lines.append("Tytuł: "+r["title"])
    if r.get("description"):lines.append("Opis ze strony: "+r["description"])
    if r.get("headings"):lines.append("Nagłówki: "+" • ".join(r["headings"][:5]))
    if r.get("paragraphs"):lines.append("Fragment treści: "+r["paragraphs"][0])
    if r.get("links"):lines.append("Linki na tej stronie (napisz np. \"otwórz link 1\"):\n"+"\n".join(str(i)+". "+x["label"]+" — "+x["url"] for i,x in enumerate(r["links"],1)))
    return "\n\n".join(lines)
