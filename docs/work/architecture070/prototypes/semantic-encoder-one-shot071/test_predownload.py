"""Actual wrapper stop before any asset acquisition, no independent split access."""
import hashlib,json,os,pathlib,subprocess,tempfile,sys,yaml
P=pathlib.Path
H=P(__file__).resolve().parent
PROP=H.parent/'study'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def write(p,obj):p.write_text(json.dumps(obj)+'\n')
manifest=sha(PROP/'manifest.json')
with tempfile.TemporaryDirectory(prefix='bob-encoder-predownload-') as td:
 root=P(td);split=root/'synthetic-split';split.mkdir();lock={'authority':False,'status':'ROOT_REVIEWED_SPLITS_AND_RUNTIME','splits':{},'runtime_wheels_sha256':sha(PROP/'runtime-wheels.json'),'runtime':{k:v['version'] for k,v in json.loads((PROP/'runtime-wheels.json').read_text())['packages'].items()}}
 for name,n in [('train',240),('calibration',80),('final',120),('ood',48)]:
  if name=='train':
   blind=PROP/'data/train-blind.json';gold=PROP/'data/train-gold.json'
  else:
   blind=split/(name+'-blind.json');write(blind,[{'mock':i} for i in range(n)])
   gold=split/(name+'-gold.json')
   if name=='calibration':write(gold,[{'mock':i} for i in range(n)])
  lock['splits'][name]={'blind_sha256':sha(blind),'gold_sha256':sha(gold) if gold.exists() else 'a'*64}
 write(split/'lock.json',lock)
 env=dict(os.environ,RUNNER_TEMP=td,BOB_ENCODER071_RESEARCH_ONLY='ROOT_REVIEWED_LOCAL_DISCRIMINATIVE_STUDY',BOB_ENCODER071_PREDOWNLOAD_ONLY='1')
 def call(expect):
  scratch=root/'bob-semantic-encoder071-mock';scratch.mkdir()
  x=subprocess.run(['bash',str(H/'one-shot-host.sh.inert'),str(PROP),str(split),str(H),str(scratch),manifest,sha(split/'lock.json')],env=env,capture_output=True,text=True,timeout=15)
  assert (x.returncode==0)==expect,(x.stdout,x.stderr)
  assert not scratch.exists(),'scratch cleanup'
  if expect:assert 'PRE-DOWNLOAD PASS' in x.stdout and 'mock stop' in x.stdout and 'Verified official pinned assets' not in x.stdout
 call(True)
 write(split/'final-gold.json',[{'mock':0}]);call(False);(split/'final-gold.json').unlink()
 write(split/'final-blind.json',[{'changed':0}]);call(False)
 print('PASS exact wrapper pre-download stop, gold-presence rejection, blind digest drift rejection, scratch cleanup (no network)')
 # Exact emitter byte roundtrip without actual result content.
 p=root/'guard.json';write(p,{'authority':False,'status':'MOCK'})
 out=subprocess.check_output([sys.executable,str(H/'emit_proof.py'),str(root)],text=True)
 import base64
 lines=out.splitlines();assert lines[0].endswith(sha(p)) and base64.b64decode(''.join(lines[1:-1]))==p.read_bytes() and lines[-1]=='BOB071_ENCODER_PROOF_END guard.json'
 print('PASS exact bounded emitter byte roundtrip')
subprocess.run(['bash','-n',str(H/'one-shot-host.sh.inert')],check=True)
y=yaml.load((H/'one-shot-workflow.yml.inert').read_text(),Loader=yaml.BaseLoader)
assert y['on']=={'push':{'branches':['bob/semantic-encoder071-probe'],'paths':['qa-work/semantic-encoder071-probe.txt']}}
assert y['permissions']=={'contents':'read'}
job=y['jobs']['study'];assert job['runs-on']=='ubuntu-24.04' and 'github.run_attempt == 1' in job['if']
for step in job['steps']:subprocess.run(['bash','-n'],input=step['run'].encode(),check=True)
assert 'upload-artifact' not in (H/'one-shot-workflow.yml.inert').read_text()
print('PASS exact Bash/YAML syntax and standard runner one-shot policy')
