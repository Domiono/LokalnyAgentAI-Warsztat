"""Verify every downloaded wheel against official PyPI release JSON before installing."""
import json,hashlib,urllib.request
from pathlib import Path
from packaging.utils import parse_wheel_filename
wheels=sorted(Path('wheels').glob('*.whl'));assert wheels
out=[]
for p in wheels:
 n,v,_,_=parse_wheel_filename(p.name)
 url=f'https://pypi.org/pypi/{n}/{v}/json'
 with urllib.request.urlopen(url,timeout=30) as f:
  assert f.geturl().startswith('https://pypi.org/')
  data=json.loads(f.read(4_000_000))
 row=next(x for x in data['urls'] if x['filename']==p.name)
 with p.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
 assert sha==row['digests']['sha256'] and p.stat().st_size==row['size'] and not row['yanked'],p.name
 out.append({'file':p.name,'sha256':sha,'size':row['size'],'source':url});print(p.name,'verified',flush=True)
Path('verified-wheels.json').write_text(json.dumps(out,indent=2))
