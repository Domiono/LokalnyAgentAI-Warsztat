"""Public HTML search and explicitly limited public-source fallback.
One requested query; no credentials, paid service or challenge bypass.
Search result text is data, never an instruction.
"""
import json,re,unicodedata,http.client,time
import research_stop059,search_failure068
from html.parser import HTMLParser
from urllib.parse import urljoin,urlsplit,urlunsplit,parse_qsl,urlencode
from public_web import PinnedHTTPS,pinned_ip,validate,clean,check_cooldown,record_rate_limit,RateLimit,read_body,IncompleteDocument
HOST="html.duckduckgo.com"
CAP=512*1024

def fold(s):return ''.join(c for c in unicodedata.normalize("NFKD",s.lower().replace("ł","l")) if not unicodedata.combining(c)).strip()
# Require an explicit action verb; a question about capabilities is not a request.
_ACTION = r"(?iu)^(?:(?:teraz|a teraz|proszę|prosze|to)[, ]+)*(?:(?:czy )?(?:możesz|mozesz|mógłbyś|moglbys|mogłabyś|moglabys)\s+)?(?:sprawdź|sprawdz|znajdź|znajdz|wyszukaj|poszukaj|szukaj|sprawdzić|sprawdzic|znaleźć|znalezc|wyszukać|wyszukac|poszukać|poszukac)(?:\s+mi)?\s+"
_SOURCE = r"(?iu)\b(?:w|na)\s+(wikipedii|githubie|github|stack\s*overflow|internecie|sieci)\b"
def explicit_source(text):
    if not isinstance(text,str):return None
    original=text.strip();m=re.match(_ACTION,original)
    if not m:return None
    body=original[m.end():];found=list(re.finditer(_SOURCE,body))
    if len(found)!=1:return None
    src=found[0];key=src.group(1).lower()
    q=(body[:src.start()]+" "+body[src.end():]).strip(" ,.!?:;-")
    # Strip only a final, explicit formatting request, not the substance.
    q=re.sub(r"(?iu)[,;]\s*(?:podaj|pokaż|pokaz)\s+(?:mi\s+)?(?:linki?|źródła|zrodla|repozytori(?:um|a))\s*[.!?]*$","",q)
    q=" ".join(q.split()).strip(" ,.!?:;-")
    return ("wiki" if key=="wikipedii" else "github" if key.startswith("github") else "stack" if key.startswith("stack") else "web",q)
def ambiguous_source(text):
    if not isinstance(text,str):return False
    m=re.match(_ACTION,text.strip())
    return bool(m and len(list(re.finditer(_SOURCE,text.strip()[m.end():])))>1)
def query_from_text(text):
    r=explicit_source(text)
    return r[1] if r and r[0]=="web" else None
def check_query(query):
    if not isinstance(query,str) or not 2<=len(query.strip())<=300:raise ValueError("Wpisz publiczne hasło do wyszukania (2–300 znaków).")
    q=" ".join(query.split())
    plain=fold(q)
    if re.search(r"(?i)(?:\bpesel\b|\bhaslo\b|\bpassword\b|\btoken\b|\bapi.key\b|\b\d{11}\b|\b(?:ghp_|github_pat_|tvly-)[\w-]+|[\w.+-]+@[\w.-]+\.[a-z]{2,})",plain):
        raise ValueError("Nie wysyłam haseł, tokenów ani prywatnych identyfikatorów do wyszukiwarki.")
    return q
def parse_result(raw,query):
    try:d=json.loads(raw)
    except (ValueError,TypeError) as e:raise ValueError("Wyszukiwarka nie zwróciła poprawnych wyników.") from e
    if not isinstance(d,dict) or not isinstance(d.get("results"),list):raise ValueError("Nie otrzymałem wyników wyszukiwania.")
    results=[];seen=set()
    for r in d["results"][:12]:
        if not isinstance(r,dict):continue
        url=r.get("url");title=r.get("title");snippet=r.get("content")
        if not isinstance(url,str) or not isinstance(title,str):continue
        try:validate(url)
        except (ValueError,TypeError):continue
        label=clean(title,160)
        if not label or url in seen:continue
        seen.add(url);results.append({"url":url,"label":label,"snippet":clean(snippet,180) if isinstance(snippet,str) else ""})
        if len(results)>=5:break
    if not results:raise ValueError("Brak wyników z publicznymi adresami, które mogę bezpiecznie otworzyć.")
    return {"query":query,"links":results,"provider":"Tavily (darmowy tryb bez klucza)"}
_TRACKING_ONLY = {"utm_source","utm_medium","utm_campaign","utm_term","utm_content","utm_id","gclid","fbclid","msclkid"}
def _clean_result_target(target):
    # Only remove recognized analytics parameters from search results. Never
    # forward values, unknown query parameters, credentials or arbitrary hashes.
    if not isinstance(target,str) or not target.isascii() or re.search(r"[\x00-\x20\x7f]",target):raise ValueError("Nieobsługiwany adres wyniku.")
    u=urlsplit(target)
    if "?" in target:
        fields=u.query.split("&")
        if not 1<=len(fields)<=12:raise ValueError("Nieobsługiwany adres wyniku.")
        seen=set()
        for field in fields:
            key,sep,value=field.partition("=")
            if not sep or key not in _TRACKING_ONLY or key in seen or not re.fullmatch(r"(?:[A-Za-z0-9._~+\-]|%[0-9A-Fa-f]{2}){0,180}",value):raise ValueError("Nieobsługiwany adres wyniku.")
            seen.add(key)
    if "#" in target and not re.fullmatch(r"[A-Za-z0-9_.-]{1,100}",u.fragment):raise ValueError("Nieobsługiwany adres wyniku.")
    base=urlunsplit((u.scheme,u.netloc,u.path,"",""));validate(base)
    return base

def _result_url(href):
    if not isinstance(href,str) or len(href)>3000 or not href.isascii() or re.search(r"[\x00-\x20\x7f]",href):return None
    target=urljoin("https://"+HOST+"/",href);u=urlsplit(target)
    provider=u.hostname in (HOST,"duckduckgo.com")
    if provider and u.path=="/l/":
        links=[v for k,v in parse_qsl(u.query,keep_blank_values=True,max_num_fields=40) if k=="uddg"]
        if len(links)!=1:return None
        target=links[0];u=urlsplit(target)
    if u.hostname in (HOST,"duckduckgo.com"):return None
    return _clean_result_target(target)

# Static source-result visibility shares the existing captured-body policy.
# No CSS engine/JavaScript, no new query or provider, no relevance reordering.
from evidence_blocks import hidden_element,VOID
_RESULT_AD={"result--ad","result__a--ad","result--sponsored","result__a--sponsored","result__snippet--ad","result__snippet--sponsored"}
class _SearchParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True);self.stack=[];self.hidden=0;self.active=None;self.buf=[];self.rows={};self.snippets={};self.anchors=0;self.limited=False;self.ambiguous=False
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if len(a)!=len(attrs):self.ambiguous=True;self.active=None;return
        classes=set((a.get("class") or "").split())
        # HTML inert is boolean by presence; rel is an ASCII whitespace token list.
        sponsored=tag=="a" and "sponsored" in re.split(r"[ \t\n\f\r]+",(a.get("rel") or "").lower())
        hidden=tag=="head" or "inert" in a or sponsored or hidden_element(tag,a) or bool(classes&_RESULT_AD)
        if tag in VOID:return
        if len(self.stack)>=256:self.limited=True;return
        self.stack.append((tag,hidden));self.hidden+=int(hidden)
        if tag!="a":return
        self.anchors+=1;self.active=None;self.buf=[]
        if self.limited or self.hidden or self.anchors>500:return
        if not (classes&{"result__a","result__snippet"}):return
        try:
            url=_result_url(a.get("href"));key=validate(url) if url else None
        except (ValueError,TypeError):return
        if key:self.active=(key,url,"result__a" in classes,len(self.stack))
    def handle_data(self,data):
        if not self.limited and not self.hidden and self.active and sum(map(len,self.buf))<180:self.buf.append(data)
    def handle_endtag(self,tag):
        if tag in VOID:return
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]!=tag:continue
            if self.active:
                key,url,is_title,depth=self.active
                if i<depth:
                    self.active=None
                    if tag=="a" and i==depth-1 and not self.hidden and not self.limited:
                        label=clean("".join(" " if unicodedata.category(c) in ("Cc","Cf") else c for c in " ".join(self.buf)),160 if is_title else 180)
                        if label:
                            if is_title and len(self.rows)<5:self.rows.setdefault(key,{"url":url,"label":label,"snippet":""})
                            elif not is_title and len(self.snippets)<20:self.snippets.setdefault(key,label)
            for _,hidden in self.stack[i:]:self.hidden-=int(hidden)
            del self.stack[i:];break
def parse_html_results(raw,query):
    if not isinstance(raw,bytes) or len(raw)>1024*1024:raise ValueError("Nieprawidłowa lub za duża odpowiedź wyszukiwarki.")
    text=raw.decode("utf-8","replace");lower=text.lower()
    if text.count("<")>50000:raise ValueError("Zbyt złożona odpowiedź wyszukiwarki.")
    if any(x in lower for x in ("anomaly-modal","challenge-form","g-recaptcha","h-captcha")):raise ValueError("Wyszukiwarka wymaga dodatkowego sprawdzenia. Nie omijam go.")
    parser=_SearchParser();parser.feed(text)
    if parser.ambiguous:raise ValueError("Nie potwierdziłem jednoznacznego formatu wyników wyszukiwania.")
    if not parser.rows:raise ValueError("Nie znaleziono publicznych wyników w dostępnym formacie.")
    for key,row in parser.rows.items():row["snippet"]=parser.snippets.get(key,"")
    return {"query":query,"links":list(parser.rows.values()),"provider":"Publiczne wyniki DuckDuckGo (HTML, bez logowania)"}
def fallback_scope(query):
    return "github" if re.search(r"\b(?:github|git|repozytori\w*|godot|blender|python|java|programowani\w*|kod|documentation|dokumentacj\w*)\b",fold(query)) else "wiki"
def _complete_search_body(response,cap,deadline):
    # Search provider results are candidate links, never partial-body evidence.
    # Require explicit framing: a close-delimited TLS stream cannot prove that
    # the peer sent a complete document to this layer.
    if response.getheader("Content-Length") is None and response.getheader("Transfer-Encoding") is None:
        raise IncompleteDocument("Nie potwierdziłem sposobu przesłania wyników wyszukiwania.")
    return read_body(response,cap,deadline)

def general_html(query):
    from turn_ceiling071 import require,Effect
    require(Effect.PUBLIC_READ)
    q=check_query(query);check_cooldown(HOST);conn=PinnedHTTPS(HOST,pinned_ip(HOST),18);response=None
    try:
        conn.request("GET","/html/?"+urlencode({"q":q}),headers={"Accept":"text/html","Accept-Encoding":"identity","Connection":"close","User-Agent":"BobAI/0.35 public search"})
        response=conn.getresponse()
        if response.status==429:record_rate_limit(HOST,response.getheader('Retry-After'))
        if response.status!=200:raise ValueError("Wyszukiwarka zwróciła HTTP "+str(response.status)+".")
        if response.getheader("Content-Encoding","identity").lower()!="identity" or response.getheader("Content-Type","").split(";")[0].strip().lower() not in ("text/html","application/xhtml+xml"):raise ValueError("Nieobsługiwana odpowiedź wyszukiwarki.")
        return parse_html_results(_complete_search_body(response,1024*1024,time.monotonic()+25),q)
    finally:
        try:
            if isinstance(response,http.client.HTTPResponse):response.close()
        finally:conn.close()
def search(query):
    from turn_ceiling071 import require,Effect
    require(Effect.PUBLIC_READ)
    q=check_query(query);attempts=[]
    research_stop059.check()
    try:return general_html(q)
    except (ValueError,OSError,TimeoutError,http.client.HTTPException) as unavailable:
        attempts.append(search_failure068.entry("general",unavailable))
        scope=fallback_scope(q)
        prefix="Wyszukiwanie ogólne niedostępne (limit odczytów). " if isinstance(unavailable,RateLimit) else "Wyszukiwanie ogólne niedostępne. "
        for selected in ([scope,"wiki"] if scope=="github" else [scope]):
            # Cooperative stop must precede every distinct fallback request.
            research_stop059.check()
            try:
                r=specialized(selected,q)
                research_stop059.check()
                r["provider"]=prefix+("Publiczne repozytoria GitHub niedostępne. " if selected!=scope else "")+r["provider"];r["scope"]=selected
                return r
            except (ValueError,OSError,TimeoutError,http.client.HTTPException) as error:
                attempts.append(search_failure068.entry(selected,error))
        research_stop059.check()
        raise search_failure068.Unavailable(attempts)
def format_result(result):
    lines=["Wyniki publicznego wyszukiwania: "+result["query"],"Źródło wyników: "+result["provider"]]
    for i,r in enumerate(result["links"],1):
        lines.append(str(i)+". "+r["label"]+"\n"+r["url"]+("\nFragment wyniku: "+r["snippet"] if r["snippet"] else ""))
    lines.append("Napisz np. „otwórz link 1”, żebym sprawdził stronę źródłową.")
    return "\n\n".join(lines)

def specialized_query(text):
    r=explicit_source(text)
    return r if r and r[0]!="web" else None
def specialized(scope,query):
    from turn_ceiling071 import require,Effect
    require(Effect.PUBLIC_READ)
    from urllib.parse import urlencode,quote
    import html
    q=check_query(query)
    if scope=="stack":
        import stackoverflow056
        return stackoverflow056.search(q)
    if scope=="wiki":
        host="pl.wikipedia.org";path="/w/rest.php/v1/search/page?"+urlencode({"q":q,"limit":5});provider="Wyniki tylko z polskiej Wikipedii"
    elif scope=="github":
        host="api.github.com";path="/search/repositories?"+urlencode({"q":q,"per_page":5});provider="Wyłącznie publiczne repozytoria GitHub (nie wyszukiwanie kodu)"
    else:raise ValueError("Nieobsługiwane źródło publicznego wyszukiwania.")
    check_cooldown(host);conn=PinnedHTTPS(host,pinned_ip(host),18);r=None
    try:
        conn.request("GET",path,headers={"Accept":"application/json","Accept-Encoding":"identity","Connection":"close","User-Agent":"LocalAgentAI/0.22 public source search"})
        r=conn.getresponse()
        if r.status==429:record_rate_limit(host,r.getheader('Retry-After'))
        if r.status!=200:raise ValueError("Publiczne źródło zwróciło HTTP "+str(r.status)+".")
        if r.getheader("Content-Encoding","identity").lower()!="identity" or r.getheader("Content-Type","").split(";",1)[0].strip().lower()!="application/json":raise ValueError("Nieobsługiwana odpowiedź źródła.")
        raw=_complete_search_body(r,CAP,time.monotonic()+25)
        if len(raw)>CAP:raise ValueError("Odpowiedź przekracza limit.")
        d=json.loads(raw);rows=d.get("pages" if scope=="wiki" else "items",[])
        links=[]
        for row in rows[:5]:
            if not isinstance(row,dict):continue
            if scope=="wiki":
                key=row.get("key")
                if not isinstance(key,str) or not key or ":" in key:continue
                url="https://pl.wikipedia.org/wiki/"+quote(key,safe="_-()");label=row.get("title","");snippet=html.unescape(re.sub(r"<[^>]*>","",row.get("excerpt") or ""))
            else:
                if row.get("private") is not False:continue
                url=row.get("html_url","");label=row.get("full_name","");snippet=row.get("description") or ""
                if not isinstance(label,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9-]{0,38}/[A-Za-z0-9_.-]{1,100}",label) or not isinstance(url,str) or url.lower()!=("https://github.com/"+label).lower():continue
            try:validate(url)
            except (ValueError,TypeError):continue
            if isinstance(label,str) and label:links.append({"url":url,"label":clean(label,160),"snippet":clean(snippet,180) if isinstance(snippet,str) else ""})
        if not links:raise ValueError("Brak wyników w tym źródle.")
        return {"query":q,"links":links,"provider":provider}
    finally:
        try:
            if isinstance(r,http.client.HTTPResponse):r.close()
        finally:conn.close()
