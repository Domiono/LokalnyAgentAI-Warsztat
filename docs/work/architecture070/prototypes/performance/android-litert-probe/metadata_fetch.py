"""Public metadata only for exact dependency coordinates, no executable code."""
import urllib.request,json,hashlib,concurrent.futures
from pathlib import Path
artifacts=[('google','com.google.ai.edge.litert','litert-api','2.5.0','aar'),('central','com.google.code.gson','gson','2.14.0','jar'),('central','org.jetbrains.kotlin','kotlin-reflect','2.4.0','jar'),('central','org.jetbrains.kotlin','kotlin-stdlib','2.4.0','jar'),('central','org.jetbrains.kotlinx','kotlinx-coroutines-android','1.11.0','jar'),('central','org.jetbrains.kotlinx','kotlinx-coroutines-core-jvm','1.11.0','jar')]
roots={'google':'https://dl.google.com/dl/android/maven2/','central':'https://repo.maven.apache.org/maven2/'}
def one(x):
 repo,g,a,v,e=x
 u=roots[repo]+g.replace('.','/')+'/'+a+'/'+v+'/'+a+'-'+v
 out=dict(coordinate=f'{g}:{a}:{v}',url=u+'.'+e)
 try:
  with urllib.request.urlopen(urllib.request.Request(u+'.'+e,method='HEAD'),timeout=20) as f:out['size']=f.headers.get('Content-Length')
  with urllib.request.urlopen(u+'.'+e+'.sha256',timeout=20) as f:out['sha256']=f.read(256).decode().strip()
  with urllib.request.urlopen(u+'.pom',timeout=20) as f:b=f.read(256*1024+1)
  assert len(b)<=256*1024;Path('metadata/'+a+'-'+v+'.pom').write_bytes(b);out['pom_sha256']=hashlib.sha256(b).hexdigest()
 except Exception as x:out['error']=str(x)
 Path('metadata/'+a+'-'+v+'-official.json').write_text(json.dumps(out,indent=2));return out
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
  for out in ex.map(one,artifacts):print(out,flush=True)
