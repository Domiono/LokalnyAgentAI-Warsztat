"""Download official pinned Manifold 4.0.0 tarball; no npm scripts."""
from pathlib import Path
import urllib.request,tarfile,io,hashlib,base64,json
p=Path(__file__).parent
url='https://registry.npmjs.org/manifold-3d/-/manifold-3d-4.0.0.tgz'
raw=urllib.request.urlopen(url,timeout=25).read(300001)
assert len(raw)==289090
assert base64.b64encode(hashlib.sha512(raw).digest()).decode()=='6N7Deai6HFLLBGp/wUiXgnj3FqWyRi0+H3iLKXM2IjnDjzQmSZnr2UgpR0iKNskxdWAj3R0Uh1sstOKi5rwv0w=='
dest=p/'package';dest.mkdir(exist_ok=True)
with tarfile.open(fileobj=io.BytesIO(raw)) as t:
    for n in ('LICENSE','manifold.js','manifold.wasm','package.json'):
        m=t.getmember('package/'+n);assert m.isfile() and m.size<=700000
        data=t.extractfile(m).read()
        if n=='manifold.js':assert hashlib.sha256(data).hexdigest()=='9219875177004a22843907ab8614dcc90f92e615f875a3d92d4ee928c0d6a56d'
        if n=='manifold.wasm':assert hashlib.sha256(data).hexdigest()=='9d749c9e04e6c2af502f2748b4f2fc667e10ecb10ed04ecd63148d8a8f001695'
        if n=='package.json':
            x=json.loads(data);assert x['name']=='manifold-3d' and x['version']=='4.0.0' and x.get('license')=='Apache-2.0' and not x.get('dependencies')
        (dest/n).write_bytes(data)
print('Verified official Manifold 4.0.0 package')
