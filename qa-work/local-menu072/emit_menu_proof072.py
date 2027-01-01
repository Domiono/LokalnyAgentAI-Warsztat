"""Bounded synthetic proof blocks, no raw token/key, no APK/screenshot contents."""
import base64,hashlib,json,pathlib,re,sys
root=pathlib.Path(sys.argv[1]);job=sys.argv[2];assert job in ("android","windows")
entries=[];payload=[];budget=0
for p in sorted(root.rglob("*"),key=lambda x:(x.name not in ("source.txt","status.txt","manual-menu-events.json","manual-menu-answer.txt","windows-menu-proof.json"),x.as_posix())):
    if not p.is_file() or p.is_symlink():continue
    name=p.relative_to(root).as_posix();raw=p.read_bytes()
    if len(raw)>8*1024*1024:continue
    digest=hashlib.sha256(raw).hexdigest();allowed=p.suffix in (".txt",".json",".log",".xml",".sha256") and len(raw)<=131072
    if allowed:
        try:
            text=raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            try:text=raw.decode("utf-16")
            except UnicodeError:allowed=False
        if allowed:
            # Never include raw auth fragments, signatures or keys.
            if re.search(r"github_pat_|-----BEGIN .*PRIVATE KEY-----|https?://[^\s]+#[A-Za-z0-9_-]{20,}|X-Agent-Token",text,re.I):allowed=False
            if len(payload)>=24 or budget+len(raw)>1024*1024:allowed=False
    entries.append({"name":name,"sha256":digest,"bytes":len(raw),"included":allowed})
    if allowed:payload.append((name,digest,raw));budget+=len(raw)
total=0
for name,digest,raw in payload:
    total+=len(raw);assert total<=1024*1024
    print("BOB072_MENU_PROOF",job,name,digest,len(raw))
    v=base64.b64encode(raw).decode("ascii")
    for i in range(0,len(v),96):print(v[i:i+96])
    print("BOB072_MENU_END",name)
m=json.dumps({"job":job,"entries":entries},separators=(",",":"),ensure_ascii=False).encode()
print("BOB072_MENU_MANIFEST",hashlib.sha256(m).hexdigest(),base64.b64encode(m).decode())
assert any(e["name"]=="source.txt" and e["included"] for e in entries)
