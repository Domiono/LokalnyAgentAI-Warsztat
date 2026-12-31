"""Check actual decoded Python PAGE, not only raw pasted JavaScript snippets."""
import ast,collections,re,subprocess
from html.parser import HTMLParser
from pathlib import Path
src=Path(__file__).resolve().parents[1]/"bob-python/gui.py"
tree=ast.parse(src.read_text(encoding="utf-8"))
page=next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign) and any(isinstance(t,ast.Name) and t.id=="PAGE" for t in n.targets))
scripts=re.findall(r"<script[^>]*>(.*?)</script>",page,re.S);assert scripts
subprocess.run(["node","--check","-"],input="\n".join(scripts),text=True,encoding="utf-8",check=True)
class P(HTMLParser):
 def __init__(self):super().__init__();self.ids=[]
 def handle_starttag(self,t,a):self.ids.extend(v for k,v in a if k=="id")
p=P();p.feed(page);counts=collections.Counter(p.ids)
assert all(counts[k]==1 for k in ("pilot070-public","pilot070-read","experience070-panel"))
assert not [k for k,n in counts.items() if n>1],[(k,n) for k,n in counts.items() if n>1]
print("PASS actual public PAGE JS syntax and unique panel DOM IDs",len(counts))
