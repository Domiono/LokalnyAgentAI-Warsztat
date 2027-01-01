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
 a=argparse.ArgumentParser();a.add_argument('--pins',required=True);a.add_argument('--dest',required=True);a.add_argument('--kind',required=True,choices=('runtime','qwen17'));x=a.parse_args()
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
  version=ver.stdout+ver.stderr;must(r['commit'][:7] in version and '13368' in version,'native runtime version identity');must(digest(s)==r['binary_sha256'],'matched runtime binary identity')
  (d/'server-path.txt').write_text(str(s)+'\n')
  (d/'runtime-proof.json').write_text(json.dumps({'archive_sha256':r['sha256'],'binary_sha256':digest(s),'version_commit':r['commit'],'tag':r['tag']},indent=2)+'\n')
  return
 m=next(r for r in pins['models'] if r['arm']==x.kind)
 api='https://huggingface.co/api/models/'+m['repo']+'/revision/'+m['revision']+'?blobs=true'
 meta=d/'metadata.json';get(api,meta,2*1024**2,45);v=json.loads(meta.read_text())
 must(v['sha']==m['revision'] and v['id']==m['repo'] and v.get('cardData',{}).get('license')==m['license'],'publisher pinned metadata')
 files=[r for r in v['siblings'] if r['rfilename']==m['file']]
 must(len(files)==1 and files[0]['size']==m['bytes'] and files[0]['blobId']==m['pointer_git_blob'] and files[0]['lfs']['sha256']==m['sha256'] and files[0]['lfs']['size']==m['bytes'] and files[0]['lfs']['pointerSize']==m['pointer_bytes'],'publisher artifact identity')
 lic=[r for r in v['siblings'] if r['rfilename']=='LICENSE']
 must(len(lic)==1 and lic[0]['size']==m['license_bytes'] and lic[0]['blobId']==m['license_git_blob'],'publisher license identity')
 # Exact small license and pointer metadata are required before any weight.
 # Raw endpoint returns Git LFS pointer only, never resolve for this check.
 rawbase='https://huggingface.co/'+m['repo']+'/raw/'+m['revision']+'/'
 license=d/'LICENSE';pointer=d/'pointer.txt'
 get(rawbase+'LICENSE',license,m['license_bytes'],45);checked(license,m['license_bytes'],m['license_sha256'])
 get(rawbase+m['file'],pointer,m['pointer_bytes'],45);checked(pointer,m['pointer_bytes'],m['pointer_sha256'])
 exact=('version https://git-lfs.github.com/spec/v1\noid sha256:'+m['sha256']+'\nsize '+str(m['bytes'])+'\n').encode()
 must(pointer.read_bytes()==exact,'raw LFS pointer content')
 def gitblob(path):
  b=path.read_bytes();return hashlib.sha1(('blob '+str(len(b))+'\0').encode()+b).hexdigest()
 must(gitblob(pointer)==m['pointer_git_blob'] and gitblob(license)==m['license_git_blob'],'raw publisher git blob identity')
 # Official source tokenizer config (small public metadata only); the actual
 # pinned GGUF template render is checked separately by the native driver.
 t=pins['template'];config=d/'tokenizer_config.json';get('https://huggingface.co/'+t['source_repo']+'/raw/'+t['revision']+'/'+t['file'],config,t['bytes'],45);checked(config,t['bytes'],t['sha256'])
 c=json.loads(config.read_text());must(hashlib.sha256(c['chat_template'].encode()).hexdigest()==t['chat_template_sha256'],'official source template identity')
 must(gitblob(config)==t['git_blob'],'official source tokenizer git blob identity')
 for k,v in t['special_tokens'].items():
  name={'im_start':'<|im_start|>','im_end':'<|im_end|>','think_start':'<think>','think_end':'</think>'}[k]
  must(c['added_tokens_decoder'][str(v)]['content']==name,'official source tokenizer special token identity')
 must(c.get('add_bos_token') is False and c.get('eos_token')=='<|im_end|>','official source tokenizer special policy')
 print('VERIFIED SMALL METADATA',m['license_sha256'],m['pointer_sha256'],t['chat_template_sha256'],flush=True)
 base='https://huggingface.co/'+m['repo']+'/resolve/'+m['revision']+'/'
 must(m['license']=='apache-2.0','default authorized proposal permits Apache-2.0 only')
 must(shutil.disk_usage(d).free>=m['bytes']+1024**3,'disk headroom')
 f=d/m['file'];get(base+m['file'],f,m['bytes'],900);checked(f,m['bytes'],m['sha256'])
 print('VERIFIED',m['arm'],m['bytes'],m['sha256'],flush=True)
if __name__=='__main__':main()
