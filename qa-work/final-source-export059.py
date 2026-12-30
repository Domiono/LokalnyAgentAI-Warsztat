"""QA-only snapshot of exact public Bob source. No build, secrets, or private files."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile

def git(*args):
    return subprocess.check_output(["git",*args])

root=Path(sys.argv[1])
root.mkdir(parents=True,exist_ok=True)
head=git("rev-parse","HEAD").decode().strip()
parent=git("rev-parse","HEAD^").decode().strip()
groups={
    "python-source":("bob-python",),
    "android-source":("bob-android",),
    "qa-source":("qa-work","docs/work",".github/workflows","creative"),
}
for name,prefix in groups.items():
    entries=[]
    tree=git("ls-tree","-r","-z",head,"--",*prefix)
    with zipfile.ZipFile(root/(name+".zip"),"w",zipfile.ZIP_DEFLATED) as z:
        for record in tree.split(b"\0"):
            if not record:continue
            meta,p=record.split(b"\t",1)
            mode,typ,sha=meta.decode("ascii").split()
            path=p.decode("utf-8")
            # Scope is public tracked source only. No checkout secrets or local state.
            assert mode in ("100644","100755") and typ=="blob",path
            assert not path.startswith("/") and ".." not in path.split("/") and "\\" not in path
            data=git("cat-file","blob",sha)
            assert hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()==sha
            # Explicitly record the Git object and bytes for every tracked file.
            entries.append({"path":path,"mode":mode,"blob_sha1":sha,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest()})
            info=zipfile.ZipInfo(path)
            info.compress_type=zipfile.ZIP_DEFLATED
            info.external_attr=(int(mode,8)&0xffff)<<16
            z.writestr(info,data)
        assert entries, name
        z.writestr("BOB-SOURCE-MANIFEST.json",json.dumps({"commit":head,"parent":parent,"scope":prefix,"files":entries},indent=2,ensure_ascii=False))
    result=root/(name+".zip")
    assert result.stat().st_size<30*1024*1024
    with zipfile.ZipFile(result) as z:
        assert z.testzip() is None
        assert set(z.namelist())=={f["path"] for f in entries}|{"BOB-SOURCE-MANIFEST.json"}
    print(name,len(entries),result.stat().st_size,hashlib.sha256(result.read_bytes()).hexdigest())
