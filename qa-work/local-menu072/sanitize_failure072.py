"""Bounded synthetic test failure evidence, no URL fragment/auth values."""
import pathlib,re,sys
raw=pathlib.Path(sys.argv[1]).read_bytes()[-65536:]
for enc in ("utf-8-sig","utf-16"):
    try:text=raw.decode(enc);break
    except UnicodeError:continue
else:text=raw.decode("utf8","replace")
text=re.sub(r"(https?://[^\s'\"]+)#[A-Za-z0-9_-]+",r"\1#[redacted]",text)
text=re.sub(r"(?i)(X-Agent-Token|Authorization|github_pat_|password|token)\s*[:=]\s*[^\s,}\]]+","[redacted]",text)
text=re.sub(r"(?i)github_pat_[A-Za-z0-9_]+","[redacted]",text)
# Exact error/AssertionError/Python source line/DOM details from synthetic QA retained.
text="\n".join(text.splitlines()[-60:])
pathlib.Path(sys.argv[2]).write_text(text,encoding="utf8")
