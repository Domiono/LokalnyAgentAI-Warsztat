"""Reproduce exact upstream parser build inputs, no package install or script execution."""
import base64,hashlib,io,json,pathlib,tarfile,urllib.request
ROOT=pathlib.Path(__file__).resolve().parent
def get(url,size,sha):
 if not (url.startswith('https://files.pythonhosted.org/') or url.startswith('https://registry.npmjs.org/')) or not 1<=size<=20_000_000:raise ValueError('pin')
 with urllib.request.urlopen(url,timeout=60) as r:b=r.read(size+1)
 if len(b)!=size or hashlib.sha256(b).hexdigest()!=sha:raise ValueError('archive hash')
 return b
def unpack(b):
 out={};total=0
 with tarfile.open(fileobj=io.BytesIO(b),mode='r:gz') as t:
  for m in t:
   p=pathlib.PurePosixPath(m.name)
   if p.is_absolute() or '..' in p.parts or len(p.parts)<1:raise ValueError('tar path')
   if m.isdir():continue
   if not m.isfile() or m.size>40_000_000:raise ValueError('tar entry')
   rel='/'.join(p.parts[1:])
   if not rel or rel in out:raise ValueError('duplicate tar')
   total+=m.size
   if total>80_000_000 or len(out)>=2000:raise ValueError('tar bounds')
   raw=t.extractfile(m).read(m.size+1)
   if len(raw)!=m.size:raise ValueError('tar size')
   out[rel]=raw
 return out
def main():
 target=ROOT/'source'
 if target.exists():raise ValueError('fresh scratch required')
 allfiles={}
 for p in json.loads((ROOT/'pins.json').read_text()):
  s=p['source'];allfiles[p['package']]=unpack(get(s['url'],s['size'],s['digests']['sha256']))
 for n in json.loads((ROOT/'upstream-headers.json').read_text()):
  pkg=n['package'].split('/')[-1];b=get(n['tarball'],n['bytes'],n['sha256'])
  if n['integrity']!='sha512-'+base64.b64encode(hashlib.sha512(b).digest()).decode():raise ValueError('npm integrity')
  vals=unpack(b);d=allfiles[pkg]
  for rel,m in n['files'].items():
   raw=vals[rel]
   if len(raw)!=m['bytes'] or hashlib.sha256(raw).hexdigest()!=m['sha256']:raise ValueError('grammar hash')
   if rel in d and raw!=d[rel]:raise ValueError('source disagreement')
   d[rel]=raw
 # Write only the exact manifest-listed build inputs, not scripts/prebuilts.
 expected=json.loads((ROOT/'source-build-lock.json').read_text())
 for path,m in expected.items():
  pkg,rel=path.split('/',1);raw=allfiles[pkg][rel]
  if len(raw)!=m['bytes'] or hashlib.sha256(raw).hexdigest()!=m['sha256']:raise ValueError('build lock')
  f=target/path;f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(raw)
 print('Exact build input files:',len(expected))
if __name__=='__main__':main()
