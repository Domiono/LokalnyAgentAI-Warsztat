"""GitHub REST 2026-03-10. Scoped session credentials and explicit, one-use plans.
Only human GUI actions may execute remote writes. Never pass tokens to the LLM.
"""
import base64, dataclasses, difflib, hashlib, json, re, secrets, sqlite3, urllib.error, urllib.parse, urllib.request
from pathlib import PurePosixPath
from dispatch_recovery import exact_candidate

API="https://api.github.com"
MAX_BYTES=80_000
EXTS={".py",".js",".ts",".java",".kt",".cpp",".h",".c",".cs",".gd",".json",".md",".txt",".toml",".html",".css",".yaml",".yml"}
class GitHubError(Exception):
    def __init__(self,message,status=None):
        super().__init__(message);self.status=status
class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self,req,fp,code,msg,headers,newurl): return None
def valid_repo(owner,repo):
    for value in (owner,repo):
        if not isinstance(value,str) or not re.fullmatch(r"[A-Za-z0-9._-]{1,100}",value) or value in (".",".."):
            raise ValueError("Nieprawidłowa nazwa repozytorium.")
def valid_file(path):
    if not isinstance(path,str) or len(path)>300 or "\\" in path or ":" in path:raise ValueError("Nieprawidłowa ścieżka.")
    parts=path.split("/")
    if not parts or any(not p or p.startswith(".") or any(w in p.lower() for w in ("secret","credential","password","token","private_key")) for p in parts) or PurePosixPath(path).suffix.lower() not in EXTS:
        raise ValueError("Tylko zwykłe tekstowe pliki projektowe. Pliki ukryte i workflow są wyłączone.")
    return path
def branch_path(branch):
    if not isinstance(branch,str) or not re.fullmatch(r"[A-Za-z0-9_][A-Za-z0-9._/-]{0,150}",branch) or ".." in branch or "//" in branch or branch.endswith(("/",".","lock")):
        raise ValueError("Nieprawidłowa nazwa gałęzi.")
    return urllib.parse.quote(branch,safe="/")
def number(i):
    value=str(i)
    if not re.fullmatch(r"[1-9][0-9]{0,20}",value):raise ValueError("Nieprawidłowy identyfikator.")
    return value
def commit_sha(value):
    if not isinstance(value,str) or not re.fullmatch(r"[0-9a-f]{40}",value):raise GitHubError("Nieprawidłowy SHA zwrócony przez GitHub.")
    return value

class Transport:
    def __init__(self,token):
        if not isinstance(token,str) or not token.startswith("github_pat_") or len(token)>300 or any(c.isspace() for c in token):
            raise ValueError("Wprowadź fine-grained personal access token (github_pat_…).")
        self.__token=token
        self.opener=urllib.request.build_opener(NoRedirect())
    def __repr__(self):return "GitHubTransport([token hidden])"
    def request(self,method,path,data=None):
        from turn_ceiling071 import require,Effect
        require(Effect.REMOTE)
        if not path.startswith("/repos/") or path.startswith("//") or "\\" in path:
            raise ValueError("Niedozwolony adres GitHub.")
        headers={"Accept":"application/vnd.github+json","Authorization":"Bearer "+self.__token,"X-GitHub-Api-Version":"2026-03-10","User-Agent":"LocalAgent/0.3"}
        req=urllib.request.Request(API+path,method=method,headers=headers,data=json.dumps(data).encode() if data is not None else None)
        if data is not None:req.add_header("Content-Type","application/json")
        try:
            with self.opener.open(req,timeout=30) as resp:
                content=resp.read(2_000_001)
                if len(content)>2_000_000:raise GitHubError("Odpowiedź GitHub przekracza limit.")
                return resp.status,json.loads(content) if content else {}
        except urllib.error.HTTPError as e:raise GitHubError("GitHub: HTTP "+str(e.code)+". Sprawdź uprawnienia, limit i repozytorium.",status=e.code) from None
        except (urllib.error.URLError,TimeoutError) as e:
            # Mutating requests are never automatically retried after uncertain delivery.
            raise GitHubError("Nie potwierdzono odpowiedzi GitHub. Sprawdź stan przed ponowną próbą.") from None


    def artifact_zip(self,path):
        from turn_ceiling071 import require,Effect
        require(Effect.REMOTE)
        if not re.fullmatch(r"/repos/[A-Za-z0-9._-]+/[A-Za-z0-9._-]+/actions/artifacts/[1-9][0-9]{0,20}/zip",path):raise ValueError("Niedozwolony adres artefaktu.")
        from artifact_photo import MAX_ZIP
        req=urllib.request.Request(API+path,headers={"Authorization":"Bearer "+self.__token,"Accept":"application/vnd.github+json","X-GitHub-Api-Version":"2026-03-10","User-Agent":"LocalAgent/0.8"})
        try:
            with self.opener.open(req,timeout=30) as resp:
                data=resp.read(MAX_ZIP+1)
        except urllib.error.HTTPError as e:
            if e.code not in (302,303,307,308):raise GitHubError("Nie odczytano archiwum GitHub.") from None
            url=e.headers.get("Location","");e.close();u=urllib.parse.urlsplit(url);host=u.hostname or ""
            if u.scheme!="https" or u.port not in (None,443) or u.username or u.password or u.fragment or not (host.endswith(".blob.core.windows.net") or host.endswith(".actions.githubusercontent.com") or host.endswith(".githubusercontent.com")):raise GitHubError("GitHub zwrócił nieoczekiwany adres archiwum.") from None
            # The signed storage URL is used without the GitHub token; no further redirects.
            with self.opener.open(urllib.request.Request(url,headers={"User-Agent":"LocalAgent/0.8"}),timeout=30) as resp:data=resp.read(MAX_ZIP+1)
        if not 0<len(data)<=MAX_ZIP:raise GitHubError("Archiwum przekracza limit.")
        return data

@dataclasses.dataclass(frozen=True)
class Plan:
    id:str
    kind:str
    details:dict

class Journal:
    """Persists only identifiers/status, not tokens or remote code."""
    def __init__(self,db):
        self.db=db
        self.db.execute("CREATE TABLE IF NOT EXISTS github_runs(repo TEXT, run_id TEXT, workflow TEXT, branch TEXT, status TEXT, conclusion TEXT, PRIMARY KEY(repo,run_id))")
        self.db.execute("CREATE TABLE IF NOT EXISTS github_branches(repo TEXT, branch TEXT, base TEXT, commit_sha TEXT, PRIMARY KEY(repo,branch))")
        self.db.execute("CREATE TABLE IF NOT EXISTS github_dispatch_pending(repo TEXT PRIMARY KEY,workflow TEXT,branch TEXT,sha TEXT,run_id TEXT,checks INTEGER NOT NULL DEFAULT 0)")
        if "checks" not in [r[1] for r in self.db.execute("PRAGMA table_info(github_dispatch_pending)")]:self.db.execute("ALTER TABLE github_dispatch_pending ADD COLUMN checks INTEGER NOT NULL DEFAULT 0")
        self.db.execute("CREATE TABLE IF NOT EXISTS github_dispatch_abandoned(repo TEXT,workflow TEXT,branch TEXT,sha TEXT,PRIMARY KEY(repo,workflow,branch,sha))")
        self.db.commit()
    def dispatch_pending(self,repo):
        return self.db.execute("SELECT workflow,branch,sha,run_id FROM github_dispatch_pending WHERE repo=?",(repo,)).fetchone()
    def start_dispatch(self,repo,workflow,branch,sha):
        with self.db:self.db.execute("INSERT INTO github_dispatch_pending(repo,workflow,branch,sha,run_id) VALUES(?,?,?,?,NULL)",(repo,workflow,branch,sha))
    def confirm_dispatch(self,repo,rid):
        with self.db:self.db.execute("UPDATE github_dispatch_pending SET run_id=? WHERE repo=?",(rid,repo))
    def dispatch_checks(self,repo,increment=False):
        if increment:
            with self.db:self.db.execute("UPDATE github_dispatch_pending SET checks=checks+1 WHERE repo=?",(repo,))
        row=self.db.execute("SELECT checks FROM github_dispatch_pending WHERE repo=?",(repo,)).fetchone()
        return row[0] if row else 0
    def abandoned(self,repo,workflow,branch,sha):
        return bool(self.db.execute("SELECT 1 FROM github_dispatch_abandoned WHERE repo=? AND workflow=? AND branch=? AND sha=?",(repo,workflow,branch,sha)).fetchone())
    def abandon_dispatch(self,repo):
        with self.db:
            row=self.dispatch_pending(repo)
            if not row or row[3]:raise GitHubError("Nie ma nieustalonego zadania do porzucenia.")
            self.db.execute("INSERT OR IGNORE INTO github_dispatch_abandoned VALUES(?,?,?,?)",(repo,*row[:3]))
            self.db.execute("DELETE FROM github_dispatch_pending WHERE repo=?",(repo,))
    def remember_branch(self,repo,branch,base,sha):
        self.db.execute("INSERT OR REPLACE INTO github_branches VALUES(?,?,?,?)",(repo,branch,base,sha));self.db.commit()
    def branches(self,repo):
        return [dict(zip(("branch","base","commit_sha"),x)) for x in self.db.execute("SELECT branch,base,commit_sha FROM github_branches WHERE repo=? ORDER BY rowid DESC LIMIT 20",(repo,))]
    def remember_run(self,repo,run_id,workflow,branch,status="queued",conclusion=None):
        self.db.execute("INSERT OR REPLACE INTO github_runs VALUES(?,?,?,?,?,?)",(repo,run_id,str(workflow),branch,status,conclusion));self.db.commit()
    def runs(self,repo):
        return [dict(zip(("run_id","workflow","branch","status","conclusion"),x)) for x in self.db.execute("SELECT run_id,workflow,branch,status,conclusion FROM github_runs WHERE repo=? ORDER BY rowid DESC LIMIT 30",(repo,))]

class RepoSession:
    def __init__(self,owner,repo,transport,journal):
        valid_repo(owner,repo);self.owner=owner;self.repo=repo;self.key=owner.lower()+"/"+repo.lower()
        self.prefix="/repos/"+owner+"/"+repo
        self.transport=transport;self.journal=journal;self.plans={}
        status,meta=self._request("GET","")
        if status!=200 or meta.get("full_name","").lower()!=self.key:raise GitHubError("Nie potwierdzono wybranego repozytorium.")
        self.base=meta["default_branch"];branch_path(self.base);self.private=bool(meta.get("private"))
    def _request(self,method,suffix,data=None):
        return self.transport.request(method,self.prefix+suffix,data)
    def _get(self,suffix):
        status,obj=self._request("GET",suffix)
        if status!=200:raise GitHubError("Nie odczytano danych.",status=status)
        return obj
    def info(self):return {"repo":self.owner+"/"+self.repo,"base":self.base,"private":self.private,"branches":self.journal.branches(self.key),"runs":self.journal.runs(self.key)}
    def check_readiness(self):
        meta=self._get("")
        if not isinstance(meta,dict) or meta.get("full_name","").lower()!=self.key:raise GitHubError("Nie potwierdzono repozytorium.")
        try:
            workflows=self._get("/actions/workflows?per_page=30").get("workflows")
            if not isinstance(workflows,list):raise GitHubError("Niepotwierdzona lista workflow.")
            count=sum(1 for x in workflows[:30] if isinstance(x,dict) and x.get("state")=="active")
        except (GitHubError,ValueError,OSError,TypeError,KeyError,AttributeError):count=None
        return {"repo":self.owner+"/"+self.repo,"workflows":count}

    def read_at(self,path,ref):
        valid_file(path);ref=commit_sha(ref)
        o=self._get("/contents/"+urllib.parse.quote(path,safe="/")+"?ref="+ref)
        if o.get("type")!="file" or o.get("encoding")!="base64" or o.get("size",MAX_BYTES+1)>MAX_BYTES:raise GitHubError("Plik nie jest zwykłym tekstem albo przekracza limit.")
        raw=base64.b64decode(o["content"],validate=False)
        if len(raw)>MAX_BYTES:raise GitHubError("Plik za duży.")
        return raw.decode("utf-8"),commit_sha(o["sha"])
    def head(self,branch=None):
        b=branch or self.base
        ref=self._get("/git/ref/heads/"+branch_path(b))
        if ref.get("ref")!="refs/heads/"+b:raise GitHubError("Odpowiedź z niewłaściwej gałęzi.")
        return commit_sha(ref["object"]["sha"])
    def read(self,path):
        return self.read_at(path,self.head())[0]
    def _plan(self,kind,details):
        p=Plan(secrets.token_hex(10),kind,details);self.plans[p.id]=p;return p
    def plan_file(self,path,content,expected_original):
        valid_file(path)
        if not isinstance(content,str) or not isinstance(expected_original,str) or max(len(content.encode()),len(expected_original.encode()))>MAX_BYTES:raise ValueError("Plik przekracza limit.")
        if content==expected_original:raise ValueError("Brak zmian.")
        base_sha=self.head()
        old,blob=self.read_at(path,base_sha)
        if old!=expected_original:raise GitHubError("Wersja z repozytorium różni się od lokalnego oryginału. Nie przygotowano zapisu.")
        b="local-agent/"+secrets.token_hex(8)
        return self._plan("file",{"path":path,"content":content,"base":self.base,"base_sha":base_sha,"blob":blob,"branch":b,"old":old})
    def _tree_entry(self,tree_sha,path):
        parts=valid_file(path).split("/")
        current=tree_sha
        for i,part in enumerate(parts):
            obj=self._get("/git/trees/"+commit_sha(current))
            if obj.get("truncated") or obj.get("sha")!=current:raise GitHubError("Niepełne drzewo GitHub.")
            hit=[x for x in obj.get("tree",[]) if x.get("path")==part]
            if len(hit)!=1:raise GitHubError("Nie znaleziono dokładnego wpisu drzewa.")
            row=hit[0]
            if i<len(parts)-1:
                if row.get("type")!="tree" or row.get("mode")!="040000":raise GitHubError("Ścieżka nie jest katalogiem.")
                current=commit_sha(row["sha"])
            elif row.get("type")=="blob" and row.get("mode") in ("100644","100755"):return row
            else:raise GitHubError("Plik nie jest zwykłym blobem Git.")
        raise GitHubError("Nie znaleziono pliku.")
    def plan_group(self,changes):
        if not isinstance(changes,list) or not 2<=len(changes)<=3:raise ValueError("Grupa musi mieć 2–3 pliki.")
        paths=[valid_file(x["path"]) for x in changes]
        if len(set(p.casefold() for p in paths))!=len(paths):raise ValueError("Powtórzona ścieżka.")
        base_sha=self.head()
        commit=self._get("/git/commits/"+base_sha)
        if commit.get("sha")!=base_sha:raise GitHubError("Niezgodny commit bazowy.")
        tree_sha=commit_sha(commit["tree"]["sha"])
        entries=[]
        for item in changes:
            path=item["path"];content=item["content"];expected=item["old"]
            if not isinstance(content,str) or not isinstance(expected,str) or content==expected or max(len(content.encode()),len(expected.encode()))>MAX_BYTES:raise ValueError("Nieprawidłowa zmiana.")
            row=self._tree_entry(tree_sha,path)
            old,blob=self.read_at(path,base_sha)
            if old!=expected or blob!=row.get("sha"):raise GitHubError("Repozytorium ma inną wersję: "+path)
            entries.append({"path":path,"content":content,"old":old,"mode":row["mode"],"blob":blob})
        return self._plan("group",{"entries":entries,"base":self.base,"base_sha":base_sha,"tree_sha":tree_sha,"branch":"local-agent/"+secrets.token_hex(8)})
    def named_workflow066(self,path):
        from workshop_generator066 import SUFFIXES,Unavailable,status,failure
        filename=SUFFIXES.get(path)
        if filename is None:raise ValueError("Nieznany generator warsztatu.")
        try:row=self._get("/actions/workflows/"+filename)
        except (GitHubError,ValueError,OSError) as exc:raise Unavailable(failure(self.key,path,status(exc))) from None
        if not isinstance(row,dict) or row.get("path")!=path:
            raise Unavailable(failure(self.key,path,"GitHub zwrócił inną ścieżkę workflow"))
        if row.get("state")!="active":
            raise Unavailable(failure(self.key,path,"Workflow nie jest aktywny"))
        try:wid=number(row.get("id"))
        except ValueError:raise Unavailable(failure(self.key,path,"Nieprawidłowy identyfikator workflow")) from None
        name=row.get("name")
        return {"id":wid,"path":path,"state":"active","name":name if isinstance(name,str) and 0<len(name)<=200 else filename}
    def workflows(self):
        r=self._get("/actions/workflows?per_page=30")
        return [{"id":x["id"],"name":x.get("name"),"path":x.get("path"),"state":x.get("state")} for x in r.get("workflows",[])[:30] if x.get("state")=="active"]
    def jobs(self,run_id):
        rid=number(run_id)
        obj=self._get("/actions/runs/"+rid+"/jobs?per_page=25")
        return [{"name":x.get("name"),"status":x.get("status"),"conclusion":x.get("conclusion"),"steps":[{k:y.get(k) for k in ("name","status","conclusion")} for y in x.get("steps",[])[:30]]} for x in obj.get("jobs",[])[:25]]
    def artifacts(self,run_id):
        rid=number(run_id)
        obj=self._get("/actions/runs/"+rid+"/artifacts?per_page=25")
        result=[];source=obj.get("artifacts",[])
        for x in source[:25]:
            if isinstance(x.get("name"),str):
                result.append({"name":x["name"],"id":str(x.get("id","")),"size_bytes":x.get("size_in_bytes"),"expired":bool(x.get("expired"))})
        snapshot={"run_url":"https://github.com/"+self.owner+"/"+self.repo+"/actions/runs/"+rid,"artifacts":result}
        # Never claim uniqueness in a known truncated list.
        total=obj.get("total_count")
        if len(source)>25 or type(total) is int and total>len(source):snapshot["snapshot_limited"]=True
        return snapshot
    def _preview_snapshot067(self,run_id,snapshot,expected_kind):
        from remote_result import selection067
        rid=number(run_id)
        if not isinstance(snapshot,dict) or snapshot.get("run_url")!="https://github.com/"+self.owner+"/"+self.repo+"/actions/runs/"+rid or snapshot.get("snapshot_limited"):
            raise GitHubError("Nie potwierdziłem tej samej pełnej listy artefaktów wykonania.")
        kind,artifact_id=selection067(snapshot.get("artifacts"))
        if kind!=expected_kind or kind not in ("photo","model") or artifact_id is None:
            raise GitHubError("Brak pojedynczego potwierdzonego artefaktu.")
        # GitHub artifact ID is bound to the exact observed run snapshot.
        # A later deletion/expiry causes a read failure, never an alternate ID.
        raw=self.transport.artifact_zip(self.prefix+"/actions/artifacts/"+number(artifact_id)+"/zip")
        if kind=="photo":
            from artifact_photo import extract_image
            return extract_image(raw),None
        from artifact_model import model_preview
        return model_preview(raw),raw
    def preview_photo(self,run_id):
        from artifact_photo import extract_image,MAX_ZIP
        rows=[x for x in self.artifacts(run_id)["artifacts"] if x.get("name") in ("ai-image","realistic-image") and not x.get("expired") and isinstance(x.get("size_bytes"),int) and 0<x["size_bytes"]<=MAX_ZIP]
        if len(rows)!=1:raise GitHubError("Brak pojedynczego małego artefaktu zdjęcia.")
        raw=self.transport.artifact_zip(self.prefix+"/actions/artifacts/"+number(rows[0]["id"])+"/zip")
        return extract_image(raw)
    def preview_model(self,run_id):
        from artifact_photo import MAX_ZIP
        from artifact_model import model_preview
        rows=self.artifacts(run_id)["artifacts"]
        hit=[r for r in rows if r.get("name")=="blender-model" and not r.get("expired") and isinstance(r.get("size_bytes"),int) and 0<r["size_bytes"]<=MAX_ZIP]
        if len(hit)!=1:raise GitHubError("Brak pojedynczego małego artefaktu modelu.")
        archive=self.transport.artifact_zip(self.prefix+"/actions/artifacts/"+number(hit[0]["id"])+"/zip")
        return model_preview(archive),archive

    def run_status(self,run_id):
        rid=number(run_id)
        r=self._get("/actions/runs/"+rid)
        if str(r.get("id"))!=rid:raise GitHubError("Niezgodny numer wykonania.")
        result={k:r.get(k) for k in ("id","name","status","conclusion","head_branch","head_sha","workflow_id")}
        self.journal.remember_run(self.key,rid,r.get("workflow_id",""),r.get("head_branch",""),r.get("status"),r.get("conclusion"))
        return result
    def dispatch_candidates(self,workflow,branch,sha):
        wid=number(workflow);commit_sha(sha);branch_path(branch)
        if not re.fullmatch(r"local-agent/[0-9a-f]{16}",branch):raise GitHubError("Odzyskiwanie tylko na odrębnej gałęzi zadania.")
        query=urllib.parse.urlencode({"branch":branch,"event":"workflow_dispatch","head_sha":sha,"per_page":100})
        return exact_candidate(self._get("/actions/workflows/"+wid+"/runs?"+query),wid,branch,sha)
    def recover_dispatch(self,selected=None):
        row=self.journal.dispatch_pending(self.key)
        if row is None:return {"run_id":None,"candidates":[]}
        wid,branch,sha,rid=row
        if rid:
            if selected is not None and number(selected)!=rid:raise GitHubError("Numer wykonania jest już potwierdzony.")
            return {"run_id":number(rid),"candidates":[]}
        matches=self.dispatch_candidates(wid,branch,sha)
        if selected is not None:
            rid=number(selected)
            if matches is None or rid not in matches:raise GitHubError("Nie potwierdzono zgodności wskazanego wykonania.")
        elif matches is not None and len(matches)==1:rid=matches[0]
        else:return {"run_id":None,"candidates":matches or []}
        self.journal.confirm_dispatch(self.key,rid)
        return {"run_id":rid,"candidates":[]}
    def plan_dispatch(self,workflow_id,branch,expected_path=None):
        wid=number(workflow_id)
        if branch not in {x["branch"] for x in self.journal.branches(self.key)}:raise ValueError("Uruchamiaj test wyłącznie na gałęzi utworzonej przez agenta.")
        sha=self.head(branch)
        if expected_path is not None:
            match=self.named_workflow066(expected_path)
            if str(match["id"])!=wid:raise GitHubError("Identyfikator generatora zmienił się. Nie uruchomię innego workflow.")
        else:
            workflows=self.workflows()
            match=next((x for x in workflows if str(x["id"])==wid),None)
            if not match:raise GitHubError("Workflow nie jest aktywny.")
        return self._plan("dispatch",{"workflow_id":wid,"workflow_name":match["name"],"branch":branch,"head_sha":sha,
                                      **({"generator_path":expected_path} if expected_path is not None else {})})
    def plan_pr(self,branch):
        if branch not in {x["branch"] for x in self.journal.branches(self.key)}:raise ValueError("Wybierz gałąź utworzoną przez agenta.")
        return self._plan("pr",{"branch":branch,"base":self.base,"head_sha":self.head(branch)})
    def describe(self,p):
        d=p.details
        if p.kind=="file":
            diff="".join(difflib.unified_diff(d["old"].splitlines(True),d["content"].splitlines(True),fromfile="GitHub",tofile="propozycja"))
            return {"id":p.id,"kind":p.kind,"repo":self.owner+"/"+self.repo,"path":d["path"],"branch":d["branch"],"base":d["base"],"diff":diff,"warning":"Powstanie nowa gałąź i commit. Istniejące workflow push/create mogą ruszyć i zużyć limit. Nie zmieniamy gałęzi głównej."}
        if p.kind=="group":
            diff="".join("".join(difflib.unified_diff(x["old"].splitlines(True),x["content"].splitlines(True),fromfile=x["path"]+" GitHub",tofile=x["path"]+" propozycja")) for x in d["entries"])
            return {"id":p.id,"kind":"group","repo":self.owner+"/"+self.repo,"paths":[x["path"] for x in d["entries"]],"branch":d["branch"],"base":d["base"],"diff":diff,"warning":"Powstanie jeden wspólny commit na nowej gałęzi. Istniejące workflow mogą ruszyć i zużyć limit. Nie zmieniamy gałęzi głównej."}
        if p.kind=="dispatch":
            return {"id":p.id,"kind":p.kind,"repo":self.owner+"/"+self.repo,"workflow":d["workflow_name"],"branch":d["branch"],"warning":"Uruchomienie istniejącego workflow może zużyć darmowy limit lub kosztować. Sprawdź budżet GitHuba. Nie uruchomimy nic bez zatwierdzenia."}
        return {"id":p.id,"kind":p.kind,"repo":self.owner+"/"+self.repo,"branch":d["branch"],"base":d["base"],"warning":"Powstanie draft PR; możliwe powiadomienia i workflow. Nie będzie automatycznego merge."}
    def execute(self,plan_id,confirmation,recover_chat=False):
        if confirmation!="TAK":raise ValueError("Wymagane świadome zatwierdzenie.")
        if plan_id not in self.plans:raise ValueError("Propozycja wygasła albo już była wykonana.")
        p=self.plans.pop(plan_id);d=p.details
        if p.kind=="file":
            if self.head()!=d["base_sha"]:raise GitHubError("Gałąź bazowa zmieniła się. Przygotuj propozycję od nowa.")
            status,obj=self._request("POST","/git/refs",{"ref":"refs/heads/"+d["branch"],"sha":d["base_sha"]})
            if status!=201 or obj.get("ref")!="refs/heads/"+d["branch"]:raise GitHubError("Nie potwierdzono utworzenia gałęzi.")
            self.journal.remember_branch(self.key,d["branch"],d["base"],d["base_sha"])
            try:
                status,obj=self._request("PUT","/contents/"+urllib.parse.quote(d["path"],safe="/"),{"message":"Local Agent: reviewed change","content":base64.b64encode(d["content"].encode()).decode(),"branch":d["branch"],"sha":d["blob"]})
                if status not in (200,201):raise GitHubError("Nie potwierdzono commitu.")
                sha=commit_sha(obj["commit"]["sha"]);self.journal.remember_branch(self.key,d["branch"],d["base"],sha)
                return {"branch":d["branch"],"commit":sha,"status":"created"}
            except Exception:
                raise GitHubError("Gałąź powstała: "+d["branch"]+". Nie potwierdzono zapisu. Sprawdź ją w GitHub przed kolejną próbą.") from None
        if p.kind=="group":
            if self.head()!=d["base_sha"]:raise GitHubError("Gałąź bazowa zmieniła się. Przygotuj propozycję od nowa.")
            entries=[{"path":x["path"],"mode":x["mode"],"type":"blob","content":x["content"]} for x in d["entries"]]
            # Create an immutable complete tree and commit, then publish only one new ref.
            status,obj=self._request("POST","/git/trees",{"base_tree":d["tree_sha"],"tree":entries})
            if status!=201:raise GitHubError("Nie potwierdzono drzewa Git.")
            tree=commit_sha(obj["sha"])
            status,obj=self._request("POST","/git/commits",{"message":"Local Agent: reviewed multi-file change","tree":tree,"parents":[d["base_sha"]]})
            if status!=201:raise GitHubError("Nie potwierdzono wspólnego commitu.")
            commit=commit_sha(obj["sha"])
            if self.head()!=d["base_sha"]:raise GitHubError("Baza zmieniła się w trakcie przygotowania. Nie opublikowano gałęzi.")
            try:
                status,obj=self._request("POST","/git/refs",{"ref":"refs/heads/"+d["branch"],"sha":commit})
                if status!=201 or obj.get("ref")!="refs/heads/"+d["branch"] or obj.get("object",{}).get("sha")!=commit:raise GitHubError("Nie potwierdzono nowej gałęzi.")
            except Exception:
                raise GitHubError("Nie potwierdzono publikacji gałęzi "+d["branch"]+". Sprawdź GitHub przed ponowną próbą.") from None
            self.journal.remember_branch(self.key,d["branch"],d["base"],commit)
            return {"branch":d["branch"],"commit":commit,"status":"created","files":len(entries)}
        if self.head(d["branch"])!=d["head_sha"]:raise GitHubError("Gałąź zmieniła się. Przygotuj nową propozycję.")
        if p.kind=="dispatch":
            if d.get("generator_path") and str(self.named_workflow066(d["generator_path"])["id"])!=d["workflow_id"]:
                raise GitHubError("Identyfikator generatora zmienił się. Nie uruchomię innego workflow.")
            if self.journal.dispatch_pending(self.key):raise GitHubError("Trwa odzyskiwanie wcześniejszego zlecenia; nie ponawiaj.")
            if self.journal.abandoned(self.key,d["workflow_id"],d["branch"],d["head_sha"]):raise GitHubError("Nie ponawiam porzuconego wykonania z tego commitu.")
            if recover_chat:
                # The creative recipe gets its own random task branch. Recovery is
                # only automatic when there was no matching dispatch before POST.
                existing=self.dispatch_candidates(d["workflow_id"],d["branch"],d["head_sha"])
                if existing!=[]:raise GitHubError("Nie potwierdzono świeżego wykonania. Nie uruchamiam ponownie.")
                self.journal.start_dispatch(self.key,d["workflow_id"],d["branch"],d["head_sha"])
            try:
                status,obj=self._request("POST","/actions/workflows/"+d["workflow_id"]+"/dispatches",{"ref":d["branch"]})
                if status==200 and obj.get("workflow_run_id"):
                    rid=number(obj["workflow_run_id"])
                    if recover_chat:self.journal.confirm_dispatch(self.key,rid)
                    self.journal.remember_run(self.key,rid,d["workflow_id"],d["branch"])
                    return {"run_id":rid,"status":"requested"}
                if status==204:return {"status":"requested_unknown_id","message":"GitHub przyjął żądanie bez ID. Nie ponawiaj; sprawdź Actions."}
                raise GitHubError("Nie potwierdzono zlecenia. Nie ponawiaj przed sprawdzeniem.")
            except Exception:
                if recover_chat:return {"status":"requested_unknown_id","message":"Nie potwierdzono odpowiedzi. Szukam istniejącego wykonania bez powtórnego zlecenia."}
                raise
        status,obj=self._request("POST","/pulls",{"title":"Local Agent: reviewed change","body":"Prepared and confirmed in Local Agent. Please review before merging.","head":d["branch"],"base":d["base"],"draft":True})
        if status!=201:raise GitHubError("Nie potwierdzono utworzenia PR.")
        return {"number":obj.get("number"),"draft":obj.get("draft"),"status":"created"}
