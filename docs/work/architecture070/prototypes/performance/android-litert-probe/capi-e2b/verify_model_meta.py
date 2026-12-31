"""One exact official model metadata check before an authorized CI download."""
import urllib.request,json,pathlib
REPO='litert-community/gemma-4-E2B-it-litert-lm'
REV='c6a1202a829ddd234650c1adaebfa7215c935c8b'
NAME='gemma-4-E2B-it.litertlm'
SHA='3bbd6af6e175fec302cf1a0ebbbf13a0dd15a446215e20abec980042d9f27415'
SIZE=2481831936
u=f'https://huggingface.co/api/models/{REPO}/revision/{REV}?blobs=true'
with urllib.request.urlopen(u,timeout=30) as r:
 if not r.url.startswith('https://huggingface.co/'):raise ValueError('unexpected metadata redirect')
 x=json.load(r)
f=next(a for a in x['siblings'] if a['rfilename']==NAME)
assert x['sha']==REV and x['gated'] is False and x.get('cardData',{}).get('license')=='apache-2.0'
assert f['size']==SIZE and f['lfs']['size']==SIZE and f['lfs']['sha256']==SHA
pathlib.Path('build/model-metadata.json').write_text(json.dumps({'repo':REPO,'revision':REV,'license':'apache-2.0','gated':False,'file':NAME,'bytes':SIZE,'sha256':SHA},indent=2))
