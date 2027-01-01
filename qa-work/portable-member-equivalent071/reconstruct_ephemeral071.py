"""Ephemeral member-equivalent reconstruction. No product upload or user data."""
import argparse,base64,hashlib,io,json,re,stat,subprocess,tarfile,zipfile
from pathlib import Path
import smoke_extracted_windows071 as smoke
# Official public archive SHA256 metadata; no binary has been acquired in proposal.
DIST={
 'llama':('https://github.com/ggml-org/llama.cpp/releases/download/b13368/llama-b13368-bin-win-cpu-x64.zip','6ddc1b22f4d41c191097cb1474e6ccc64d76f006c2b178cb04c61e64cddc103f',40*1024**2),
 'llama-license':('https://raw.githubusercontent.com/ggml-org/llama.cpp/7b923e60af99239b876f33c192b736623ab573cf/LICENSE','94f29bbed6a22c35b992c5c6ebf0e7c92f13b836b90f36f461c9cf2f0f1d010d',1078),
 'sd':('https://github.com/leejet/stable-diffusion.cpp/releases/download/master-955-b7a74e6/sd-master-b7a74e6-bin-win-cpu-x64.zip','08c6b1015370f10c3ee1e689b42738d6281c910b375aefc755f3b49989e779a1',25*1024**2),
 'python':('https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip','4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3',15*1024**2),
 'node':('https://nodejs.org/dist/v24.24.0/node-v24.24.0-win-x64.zip','97cde0e6f2bfc44422cdb37ea507ca06f257b8bd70852ee532d44684e46561fc',40*1024**2),
 'manifold':('https://registry.npmjs.org/manifold-3d/-/manifold-3d-4.0.0.tgz',None,289090),
 'sd-license':('https://huggingface.co/samoudi/sd-turbo-gguf/resolve/b434bdbb4e78e9d1dfcf49b0d421b0214d3b422c/LICENSE.md','d6f6b1a4dce5c852bd6d7d9482d002baf0ccdb71e662250b73be9eec8764ee8d',11852),
 'sd-notice':('https://huggingface.co/samoudi/sd-turbo-gguf/resolve/b434bdbb4e78e9d1dfcf49b0d421b0214d3b422c/NOTICE.txt','884974eaf86a4b9ba89b2e614c9a3dc72e64d395144b91ba4a516908e010698e',635)}
MANIFOLD='6N7Deai6HFLLBGp/wUiXgnj3FqWyRi0+H3iLKXM2IjnDjzQmSZnr2UgpR0iKNskxdWAj3R0Uh1sstOKi5rwv0w=='
MODEL_NOTE='Model zostanie pobrany wyłącznie po potwierdzeniu użytkownika. Można także wskazać własny GGUF.'.encode()
PTH=b'python312.zip\n.\n..\n'
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def fetch(key,destination):
 url,h,cap=DIST[key];need(not destination.exists(),'new official download path')
 # HTTPS-only redirects, no secrets/weights; no arbitrary URL or alternative provider.
 subprocess.run(['curl.exe','--fail','--silent','--show-error','--location','--proto','=https','--proto-redir','=https','--max-time','180','--max-filesize',str(cap),'--output',str(destination),url],check=True,timeout=190)
 n,actual=smoke.digest(destination);need(0<n<=cap,'official download bound')
 if key=='manifold':need(n==289090 and base64.b64encode(hashlib.sha512(destination.read_bytes()).digest()).decode()==MANIFOLD,'official manifold SHA512')
 else:need(actual==h,'official archive/file SHA256: '+key)
 return {'sha256':actual,'bytes':n}
def zsafe(n):
 return isinstance(n,str) and not n.startswith('/') and '\\' not in n and all(x and x not in ('.','..') and not x.endswith((' ','.')) and ':' not in x for x in n.rstrip('/').split('/'))
def select_zip(z,leaf,row,full=None):
 # Distribution hash pinned; exact matching basename permitted only if unique.
 # Extra binaries from upstream archive never copied/loaded. No substitute.
 infos=z.infolist();names=[i.filename for i in infos]
 need(len(names)==len(set(names))==len({n.casefold() for n in names}) and all(zsafe(n) for n in names),'official archive unsafe names')
 candidates=[i for i in infos if not i.is_dir() and (i.filename==full if full else i.filename.rsplit('/',1)[-1]==leaf)]
 need(len(candidates)==1,'official exact member missing/ambiguous: '+leaf);i=candidates[0]
 need(not stat.S_ISLNK(i.external_attr>>16) and not i.flag_bits&1 and i.file_size==row['bytes'] and i.file_size<=200*1024**2,'official member metadata: '+leaf)
 b=z.read(i);need((len(b),sha(b))==(row['bytes'],row['sha256']),'official member bytes differ: '+leaf)
 return b
def select(plan,source,downloads):
 # Collect only exact selected package members from explicit official origins.
 zips={k:zipfile.ZipFile(downloads/k) for k in ('llama','sd','python','node')}
 tar=tarfile.open(downloads/'manifold','r:gz')
 try:
  for name,row in sorted(plan['entries'].items()):
   need(smoke.safe(name),'unsafe selected destination')
   n=name[len(smoke.PREFIX):];o=row['origin']
   if o['input']=='stage11_source':
    need(o['member']=='bob-python/'+n,'selected source origin')
    b=(source/o['member']).read_bytes()
   elif o['input']=='reviewed_generated_literal':b=o['utf8_text'].encode()
   elif o['input']=='actual_released_070_zip':
    if n=='llama/LICENSE':
     need((row['bytes'],row['sha256'])==(1078,DIST['llama-license'][1]),'exact prior llama LICENSE member pin')
     b=(downloads/'llama-license').read_bytes()
    elif n=='models/DODAJ-MODEL.txt':b=MODEL_NOTE
    elif n=='python/python312._pth':b=PTH
    elif n=='sd/SD-Turbo-LICENSE.md':b=(downloads/'sd-license').read_bytes()
    elif n=='sd/SD-Turbo-NOTICE.txt':b=(downloads/'sd-notice').read_bytes()
    elif n.startswith('geometry/node-runtime/'):
     leaf=n.rsplit('/',1)[-1];need(leaf in ('node.exe','LICENSE'),'Node member scope')
     b=select_zip(zips['node'],leaf,row,'node-v24.24.0-win-x64/'+leaf)
    elif n.startswith('geometry/package/'):
     leaf=n.rsplit('/',1)[-1];need(leaf in ('LICENSE','manifold.js','manifold.wasm','package.json'),'Manifold member scope')
     i=tar.getmember('package/'+leaf);need(i.isfile() and i.size==row['bytes'],'Manifold member metadata')
     with tar.extractfile(i) as f:b=f.read(row['bytes']+1)
    else:
     kind,leaf=n.split('/',1);need(kind in ('llama','sd','python') and '/' not in leaf,'official runtime scope')
     b=select_zip(zips[kind],leaf,row)
   else:raise ValueError('unknown source scope')
   need((len(b),sha(b))==(row['bytes'],row['sha256']),'selected exact member mismatch: '+n)
   yield name,b
 finally:
  for z in zips.values():z.close()
  tar.close()
def main(a):
 need(a.plan.is_file() and sha(a.plan.read_bytes())==smoke.PLAN,'reviewed selected member plan')
 plan=json.loads(a.plan.read_bytes());need(len(plan['entries'])==770 and plan['uncompressed_bytes']==220064419,'exact plan scope')
 # Source map verification is independent of checkout conversion and probe scripts.
 # Workflow materializes exact raw Git blobs, verifies actual map/tree before this step.
 need(sha(a.source_proof.read_bytes())==a.source_proof_sha,'exact source proof measured')
 src=json.loads(a.source_proof.read_bytes());need((src['head'],src['tree'],src['sha256_manifest'],src['tracked_files'])==(smoke.HEAD,smoke.TREE,smoke.MAP,5393),'exact source proof')
 need(a.directory.is_dir() and len(list(a.directory.iterdir()))==0,'fresh ephemeral workspace')
 downloads=a.directory/'official';downloads.mkdir();distribution={k:fetch(k,downloads/k) for k in DIST}
 out=a.directory/'LokalnyAgentAI-0.71-Windows-x64-portable.zip';selected={}
 # Actual ephemeral ZIP only, never published or delivered. Verify all rows before PE.
 with zipfile.ZipFile(out,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=9,allowZip64=False) as z:
  for n,b in select(plan,a.source,downloads):
   i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;i._compresslevel=9;i.create_system=0;i.external_attr=32;z.writestr(i,b)
 with zipfile.ZipFile(out) as z:
  need(z.namelist()==sorted(plan['entries']) and z.testzip() is None,'ephemeral ZIP membership/CRC')
  for i in z.infolist():
   b=z.read(i);row=plan['entries'][i.filename];need((len(b),sha(b))==(row['bytes'],row['sha256']),'ephemeral ZIP exact bytes')
   selected[i.filename]={'bytes':len(b),'sha256':sha(b),'CRC32':f'{i.CRC:08x}'}
 size,h=smoke.digest(out)
 proof={'status':'PASS_EXACT_WINDOWS_PORTABLE_ZIP','head':smoke.HEAD,'tree':smoke.TREE,'source_manifest_sha256':smoke.MAP,'plan_sha256':smoke.PLAN,'entry_count':len(selected),'total_uncompressed_bytes':sum(x['bytes'] for x in selected.values()),'package_bytes':size,'package_sha256':h,'members':selected,'ephemeral_member_equivalent_only':True}
 smoke.verify_scope(plan,proof,h)
 raw=(json.dumps(proof,sort_keys=True,separators=(',',':'))+'\n').encode();(a.directory/'windows-portable-member-proof071.json').write_bytes(raw)
 print(json.dumps({'status':'PASS_EPHEMERAL_MEMBER_EQUIVALENCE','source_head':smoke.HEAD,'member_plan_sha256':smoke.PLAN,'member_count':770,'uncompressed_bytes':220064419,'ephemeral_package_sha256':h,'ephemeral_proof_sha256':sha(raw),'official_distribution_hashes':distribution,'outer_release_package_identity':'NOT_ASSERTED','payload_upload':False},sort_keys=True))
if __name__=='__main__':
 p=argparse.ArgumentParser()
 for n in ('plan','source','source-proof','directory'):p.add_argument('--'+n,type=Path,required=True)
 p.add_argument('--source-proof-sha',required=True);main(p.parse_args())
