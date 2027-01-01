"""Read small official PyPI release metadata only, never wheel files/install."""
import urllib.request,json,hashlib,concurrent.futures,pathlib
from packaging.tags import sys_tags
from packaging.utils import parse_wheel_filename,canonicalize_name
from packaging.requirements import Requirement
from packaging.markers import default_environment
from packaging.version import Version
D=pathlib.Path(__file__).parent
VERSIONS={'onnxruntime':'1.23.2','tokenizers':'0.22.1','numpy':'2.3.5','scikit-learn':'1.8.0','scipy':'1.17.0','joblib':'1.5.3','threadpoolctl':'3.6.0','coloredlogs':'15.0.1','humanfriendly':'10.0','flatbuffers':'25.9.23','packaging':'25.0','protobuf':'6.33.1','sympy':'1.14.0','mpmath':'1.3.0','huggingface-hub':'0.36.0','filelock':'3.20.0','fsspec':'2025.10.0','hf-xet':'1.2.0','pyyaml':'6.0.3','requests':'2.32.5','tqdm':'4.67.1','typing-extensions':'4.15.0','urllib3':'2.5.0','certifi':'2025.11.12','charset-normalizer':'3.4.4','idna':'3.11'}
VERSIONS={canonicalize_name(k):v for k,v in VERSIONS.items()};tags={t:i for i,t in enumerate(sys_tags())};env=default_environment();assert env['python_version']=='3.12' and env['sys_platform']=='linux' and env['platform_machine']=='x86_64';env['extra']=''
def get(kv):
 n,v=kv;u=f'https://pypi.org/pypi/{n}/{v}/json'
 with urllib.request.urlopen(u,timeout=25) as f:b=f.read(4*1024**2+1)
 assert len(b)<=4*1024**2;x=json.loads(b);assert canonicalize_name(x['info']['name'])==n and str(Version(x['info']['version']))==str(Version(v));options=[]
 for w in x['urls']:
  if not w['filename'].endswith('.whl') or w.get('yanked'):continue
  name,version,build,tt=parse_wheel_filename(w['filename']);matched=[tags[z] for z in tt if z in tags and (z.platform=='any' or z.platform.startswith('manylinux') and z.platform.endswith('x86_64') and int(z.platform.split('_')[2])<=39 if z.platform.startswith('manylinux_2_') else z.platform in ('any','manylinux2014_x86_64','manylinux2010_x86_64','manylinux1_x86_64'))]
  if matched:options.append((min(matched),w))
 assert options,n;_,w=min(options,key=lambda k:(k[0],k[1]['filename']));assert w['url'].startswith('https://files.pythonhosted.org/')
 deps=[]
 for r in x['info'].get('requires_dist') or []:
  q=Requirement(r)
  if q.marker and not q.marker.evaluate(env):continue
  k=canonicalize_name(q.name);assert k in VERSIONS,(n,'missing dependency',r);assert Version(VERSIONS[k]) in q.specifier,(n,'dependency version',r,VERSIONS[k]);deps.append(str(q))
 return n,{'version':v,'metadata_sha256':hashlib.sha256(b).hexdigest(),'metadata_bytes':len(b),'wheel':w['filename'],'bytes':w['size'],'sha256':w['digests']['sha256'],'url':w['url'],'dependencies':deps,'license_expression':x['info'].get('license_expression'),'license_classifiers':[c for c in x['info'].get('classifiers',[]) if c.startswith('License ::')],'license_metadata':(x['info'].get('license') or '')[:180]}
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(max_workers=4) as e:rows=dict(e.map(get,sorted(VERSIONS.items())))
 out={'status':'METADATA_ONLY_NO_WHEELS_DOWNLOADED','platform':'Linux x86_64 CPython3.12 manylinux<=2.39','packages':rows,'total_wheel_bytes':sum(x['bytes'] for x in rows.values()),'no_install':True}
 (D/'runtime-wheels.json').write_text(json.dumps(out,indent=2)+'\n');print('exact wheel metadata',len(rows),out['total_wheel_bytes'])
