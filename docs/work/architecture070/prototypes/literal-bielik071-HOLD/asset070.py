"""Official exact pinned disposable assets. No credentials, cache, retry or mirrors."""
import argparse,hashlib,json,pathlib,subprocess,tarfile,shutil,os
P=pathlib.Path
def must(x,r):
 if not x:raise RuntimeError(r)
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024**2),b''):h.update(b)
 return h.hexdigest()
def get(url,path,cap,seconds):
 must(url.startswith(('https://huggingface.co/','https://github.com/ggml-org/llama.cpp/')),'official origin')
 must(not path.exists(),'refusing to overwrite asset')
 subprocess.run(['curl','-fLsS','--proto','=https','--proto-redir','=https','--max-time',str(seconds),'--max-filesize',str(cap),'--output',str(path),url],check=True,timeout=seconds+5)
 must(path.stat().st_size<=cap,'download cap')
def checked(path,size,sha):
 must(path.stat().st_size==size and digest(path)==sha,'asset pin mismatch')
def main():
 a=argparse.ArgumentParser();a.add_argument('--pins',required=True);a.add_argument('--dest',required=True);a.add_argument('--kind',required=True,choices=('runtime','bielik15','ministral'));x=a.parse_args()
 pins=json.loads(P(x.pins).read_text());d=P(x.dest);d.mkdir(parents=True,exist_ok=False)
 if x.kind=='runtime':
  r=pins['runtime'];f=d/r['name'];get(r['url'],f,r['bytes'],180);checked(f,r['bytes'],r['sha256'])
  dest=d/'unpacked';dest.mkdir()
  with tarfile.open(f,'r:gz') as t:
   entries=t.getmembers();must(len(entries)<=2000 and sum(m.size for m in entries)<=512*1024**2,'archive bound')
   must(all(m.isfile() or m.isdir() or m.issym() or m.islnk() for m in entries),'archive special member')
   # Standard Python safe data filter refuses absolute/traversal/external links.
   t.extractall(dest,filter='data')
  servers=[p for p in dest.rglob('llama-server') if p.is_file() and p.resolve().is_relative_to(dest.resolve())]
  must(len(servers)==1,'native server not unique');s=servers[0].resolve();must(os.access(s,os.X_OK),'server not executable')
  env={**os.environ,'LD_LIBRARY_PATH':str(s.parent)}
  ver=subprocess.run([str(s),'--version'],check=True,capture_output=True,text=True,timeout=30,env=env)
  version=ver.stdout+ver.stderr;must(r['commit'][:7] in version and '13368' in version,'native runtime version identity')
  (d/'server-path.txt').write_text(str(s)+'\n')
  (d/'runtime-proof.json').write_text(json.dumps({'archive_sha256':r['sha256'],'binary_sha256':digest(s),'version_commit':r['commit'],'tag':r['tag']},indent=2)+'\n')
  return
 m=next(r for r in pins['models'] if r['arm']==x.kind)
 api='https://huggingface.co/api/models/'+m['repo']+'/revision/'+m['revision']+'?blobs=true'
 meta=d/'metadata.json';get(api,meta,2*1024**2,45);v=json.loads(meta.read_text())
 must(v['sha']==m['revision'] and v['id']==m['repo'] and v.get('cardData',{}).get('license')==m['license'],'publisher pinned metadata')
 files=[r for r in v['siblings'] if r['rfilename']==m['file']]
 must(len(files)==1 and files[0]['size']==m['bytes'] and files[0]['lfs']['sha256']==m['sha256'],'publisher artifact identity')
 base='https://huggingface.co/'+m['repo']+'/resolve/'+m['revision']+'/'
 must(m['license']=='apache-2.0','default authorized proposal permits Apache-2.0 only')
 must(m['arm']=='bielik15','only reviewed lighter arm')
 rawbase='https://huggingface.co/'+m['repo']+'/raw/'+m['revision']+'/'
 for label,name in (('pointer',m['file']),('card','README.md')):
  item=d/(label+'.txt');get(rawbase+name,item,m[label+'_bytes'],45);checked(item,m[label+'_bytes'],m[label+'_sha256']);b=item.read_bytes();must(hashlib.sha1(b'blob '+str(len(b)).encode()+b'\0'+b).hexdigest()==m[label+'_git_blob'],'official raw blob identity')
  if label=='pointer':must(b==('version https://git-lfs.github.com/spec/v1\noid sha256:'+m['sha256']+'\nsize '+str(m['bytes'])+'\n').encode(),'official LFS pointer identity')
  else:must('license: apache-2.0' in b.decode('utf8'),'official card license')
 print('VERIFIED official raw pointer/card before weights',m['pointer_sha256'],m['card_sha256'],flush=True)
 must(shutil.disk_usage(d).free>=m['bytes']+1024**3,'disk headroom')
 f=d/m['file'];get(base+m['file'],f,m['bytes'],900);checked(f,m['bytes'],m['sha256'])
 print('VERIFIED',m['arm'],m['bytes'],m['sha256'],flush=True)
if __name__=='__main__':main()
