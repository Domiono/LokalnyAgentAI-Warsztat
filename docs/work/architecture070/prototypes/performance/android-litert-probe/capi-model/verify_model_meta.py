"""One exact official model metadata check before an authorized CI download."""
import urllib.request,json,pathlib
REPO='litert-community/gemma-4-E4B-it-litert-lm'
REV='b36a48015f01c40eb6f973fc4dd3b7e67d1f734e'
NAME='gemma-4-E4B-it.litertlm'
SHA='5fe10535721076d52470ace26f54952b1648fbbaf5e56f707e5432a74dc5bd1d'
SIZE=3486040064
u=f'https://huggingface.co/api/models/{REPO}/revision/{REV}?blobs=true'
with urllib.request.urlopen(u,timeout=30) as r:
 if not r.url.startswith('https://huggingface.co/'):raise ValueError('unexpected metadata redirect')
 x=json.load(r)
f=next(a for a in x['siblings'] if a['rfilename']==NAME)
assert x['sha']==REV and x['gated'] is False and x.get('cardData',{}).get('license')=='apache-2.0'
assert f['size']==SIZE and f['lfs']['size']==SIZE and f['lfs']['sha256']==SHA
pathlib.Path('build/model-metadata.json').write_text(json.dumps({'repo':REPO,'revision':REV,'license':'apache-2.0','gated':False,'file':NAME,'bytes':SIZE,'sha256':SHA},indent=2))
