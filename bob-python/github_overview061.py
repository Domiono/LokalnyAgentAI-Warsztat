"""Public repository screening: identity, maintenance metadata, README excerpt.
No clone, install, execution, inferred license or private repository access.
"""
import base64,datetime,hashlib,http.client,json,re
import public_web
from github_issues056 import REPO,CAP
from github_license057 import repo_check
from github_tree058 import safe
from github_issue_detail060 import fetch
from project_read import scrub
BAD="Nie potwierdziłem publicznych informacji o repozytorium. Podaj nazwę właściciel/repozytorium lub numer wyniku GitHub."
def request(text):
    if not isinstance(text,str) or len(text)>200:return None
    m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|oceń|ocen|pokaż|pokaz)\s+(?:repozytorium|projekt GitHub)\s+"+REPO+r"(?:\s+(?:czy jest aktywne|pod kątem wykorzystania|pod katem wykorzystania))?[ .!?]*",text.strip())
    if m:return (m[1],0)
    m=re.fullmatch(r"(?iu)(?:sprawdź|sprawdz|oceń|ocen)\s+repozytorium\s+(?:nr\.?\s*)?([1-5])[ .!?]*",text.strip())
    return ("",int(m[1])) if m else None

def selected(a,n):
    if not isinstance(a,dict) or a.get("kind")!="search" or a.get("scope")!="github":raise ValueError(BAD)
    rows=a.get("links")
    if not isinstance(rows,list) or not 1<=n<=min(5,len(rows)):raise ValueError(BAD)
    host,path=public_web.validate(rows[n-1]["url"])
    if host!="github.com" or not re.fullmatch("/"+REPO,path):raise ValueError(BAD)
    return repo_check(path[1:])

def metadata(raw,repo):
    if len(raw)>CAP:raise ValueError(BAD)
    d=json.loads(raw);url="https://github.com/"+repo
    if not isinstance(d,dict) or not isinstance(d.get("full_name"),str) or d["full_name"].lower()!=repo.lower() or not isinstance(d.get("html_url"),str) or d["html_url"].lower()!=url.lower() or d.get("private") is not False or d.get("visibility")!="public":raise ValueError(BAD)
    if any(type(d.get(k)) is not bool for k in ("archived","disabled","fork")) or any(type(d.get(k)) is not int or not 0<=d[k]<=10**9 for k in ("stargazers_count","open_issues_count","forks_count")):raise ValueError(BAD)
    branch=d.get("default_branch");pushed=d.get("pushed_at")
    if not isinstance(branch,str) or not re.fullmatch(r"[A-Za-z0-9_.-]+(?:/[A-Za-z0-9_.-]+){0,4}",branch) or len(branch)>100 or ".." in branch:raise ValueError(BAD)
    if not isinstance(pushed,str) or not re.fullmatch(r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ",pushed):raise ValueError(BAD)
    datetime.datetime.strptime(pushed,"%Y-%m-%dT%H:%M:%SZ")
    license_data=d.get("license");spdx=license_data.get("spdx_id") if isinstance(license_data,dict) else None
    if not isinstance(spdx,str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.+-]{0,80}",spdx) or spdx=="NOASSERTION":spdx="nie potwierdzono"
    return d,branch,pushed,spdx

def plain_excerpt(body):
    # A quote must come from one contiguous paragraph. Never skip a line
    # inside it or strip punctuation/markup so unrelated phrases become joined.
    marked=[];fenced=False
    for row in body.replace("\r\n","\n").replace("\r","\n").split("\n"):
        boundary=row.strip().startswith(("```","~~~"))
        marked.append("~" if fenced or boundary else row)
        if boundary:fenced=not fenced
    normalized="\n".join(marked)
    for paragraph in re.split(r"\n[ \t]*\n",normalized)[:80]:
        rows=paragraph.strip().splitlines()
        if not rows or len(rows)>20:continue
        if any(not l.strip() or l.lstrip().startswith(("#","<","![","- ","* ",">","|","\x60","~","=")) or scrub(l.strip())!=l.strip() for l in rows):continue
        text=" ".join(" ".join(rows).split())
        if not text or not text[0].isupper() or re.search(r"https?://|@|[\x00-\x1f<>\[\]{}*_`~|]|-----BEGIN |github_pat_|ghp_",text,re.I):continue
        words=text.split()
        if len(words)<5:continue
        out=[]
        for word in words[:20]:
            if len(" ".join(out+[word]))>220:break
            out.append(word)
        if len(out)>=5:return " ".join(out)
    return ""
def readme(raw,repo):
    if len(raw)>CAP:raise ValueError(BAD)
    d=json.loads(raw)
    if not isinstance(d,dict):raise ValueError(BAD)
    path=d.get("path");size=d.get("size");sha=d.get("sha");url=d.get("html_url");encoded=d.get("content")
    if not isinstance(path,str) or not safe(path) or not re.fullmatch(r"(?i)readme(?:\.(?:md|markdown|rst|txt))?",path.rsplit("/",1)[-1]) or d.get("type")!="file" or d.get("target") or d.get("submodule_git_url") or d.get("encoding")!="base64" or type(size) is not int or not 0<=size<=128*1024 or not isinstance(sha,str) or not re.fullmatch(r"[a-f0-9]{40}",sha) or not isinstance(encoded,str):raise ValueError(BAD)
    host,link=public_web.validate(url)
    if host!="github.com" or not link.lower().startswith(("/"+repo+"/blob/").lower()) or not link.endswith("/"+path):raise ValueError(BAD)
    b=base64.b64decode(encoded.replace("\n","").replace("\r",""),validate=True)
    if len(b)!=size or hashlib.sha1(f"blob {size}\0".encode()+b).hexdigest()!=sha:raise ValueError(BAD)
    t=b.decode("utf-8-sig","strict")
    if any(ord(c)<32 and c not in "\r\n\t" or ord(c)==127 for c in t) or re.search(r"-----BEGIN .*PRIVATE KEY-----",t):raise ValueError(BAD)
    return path,sha,url,plain_excerpt(t)

def run(cmd,a):
    repo,n=cmd
    if not repo:repo=selected(a,n)
    repo_check(repo)
    base="/repos/"+repo
    d,branch,pushed,spdx=metadata(fetch(base),repo)
    state="zarchiwizowane" if d["archived"] else "wyłączone" if d["disabled"] else "niezarchiwizowane"
    lines=[f"Publiczne repozytorium GitHub: {repo}.",f"Stan: {state}; "+("fork." if d["fork"] else "nie jest forkiem."),
           f"Ostatni push wg GitHub: {pushed} (UTC).",f"Domyślna gałąź: {branch}.",
           f"Gwiazdki: {d['stargazers_count']}; forki: {d['forks_count']}; otwarte zgłoszenia i PR wg GitHub: {d['open_issues_count']}.",
           f"Licencja wykryta przez GitHub: {spdx}."]
    links=[{"url":"https://github.com/"+repo,"label":"Repozytorium","snippet":""}]
    try:
        path,sha,url,text=readme(fetch(base+"/readme"),repo)
        lines.extend([f"README: {path} (zweryfikowany blob {sha[:12]}).",f"Krótki cytat z README: „{text}”." if text else "Nie znalazłem krótkiego ciągłego fragmentu README bez odsyłaczy i znaczników.",f"Źródło README: {url}"])
        links.append({"url":url,"label":"README","snippet":""})
    except (OSError,ValueError,TypeError,KeyError,AttributeError,TimeoutError,http.client.HTTPException):
        lines.append("Nie potwierdziłem README; nie zgaduję jego treści.")
    lines.append("To dane do wstępnej oceny, nie dowód jakości, bezpieczeństwa, kompatybilności ani praw do wszystkich zasobów. Nie pobierałem projektu ani nie uruchamiałem kodu.\nŹródło: "+links[0]["url"])
    return "\n".join(lines),{"kind":"search","scope":"repo_overview061","query":repo,"links":links}
