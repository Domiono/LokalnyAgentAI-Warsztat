"""Exact previous search, test only."""
import os,re,hashlib
from pathlib import Path
from agent import HIDDEN,MAX_FILE
def search(self, query, directory="", *, with_locations=False):
    if not isinstance(query,str) or not 2<=len(query)<=120 or "\n" in query:raise ValueError("Wpisz fragment nazwy lub kodu (2–120 znaków).")
    root=self.search_root(directory)
    term=query.casefold(); matches=[]; scanned=0; skipped=0; size=0; visited=0; directories=0
    for base,dirs,files in os.walk(root,followlinks=False):
        directories+=1
        if directories>500:return {"matches":matches,"scanned":scanned,"skipped":skipped,"truncated":True}
        dirs[:]=sorted(d for d in dirs if not d.startswith(".") and d.lower() not in HIDDEN and not any(s in d.lower() for s in ("secret","credential","password","private_key","token")) and not (Path(base)/d).is_symlink())
        for fn in sorted(files):
            visited+=1
            if visited>3000 or scanned>=300 or size>=4*1024**2 or len(matches)>=30:
                return {"matches":matches,"scanned":scanned,"skipped":skipped,"truncated":True}
            rel=(Path(base)/fn).relative_to(self.root).as_posix()
            try:
                p=self.path(rel)
                if not p.is_file() or p.stat().st_size>MAX_FILE:continue
                if size+p.stat().st_size>4*1024**2:return {"matches":matches,"scanned":scanned,"skipped":skipped,"truncated":True}
                size+=p.stat().st_size
                if with_locations:
                    with p.open("rb") as f:raw=f.read(MAX_FILE+1)
                    if len(raw)>MAX_FILE:continue
                    value=raw.decode("utf-8");revision=hashlib.sha256(raw).hexdigest()
                else:value=self.read(rel)
                from project_read import scrub
                if "-----BEGIN " in value and "PRIVATE KEY-----" in value:skipped+=1;continue
                scanned+=1
                # Search results are bounded snippets, not instructions.
                for lineno,line in enumerate(re.split(r"\r\n|\r|\n",value) if with_locations else value.splitlines(),1):
                    if term in line.casefold():
                        item={"path":rel,"line":lineno,"text":scrub(line)[:200]}
                        if with_locations:
                            if scrub(line)!=line:continue
                            item["sha"]=revision
                        matches.append(item)
                        if len(matches)>=30:return {"matches":matches,"scanned":scanned,"skipped":skipped,"truncated":True}
                if term in rel.casefold() and not any(m["path"]==rel for m in matches):
                    matches.append({"path":rel,"line":None,"text":"pasująca nazwa pliku"})
            except (ValueError,OSError,UnicodeError):skipped+=1
    return {"matches":matches,"scanned":scanned,"skipped":skipped,"truncated":False}
