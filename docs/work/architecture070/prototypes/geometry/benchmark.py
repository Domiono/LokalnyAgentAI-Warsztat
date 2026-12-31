import json,subprocess,pathlib,time,hashlib,copy,sys
from verify import verify,glb
P=pathlib.Path(__file__).parent
def box(*size):return dict(op='box',size=size)
def sph(r):return dict(op='sphere',radius=r,segments=32)
def cyl(h,r,top=None):return dict(op='cylinder',height=h,radiusLow=r,radiusHigh=r if top is None else top,segments=64)
def transform(op,value,s):return dict(op=op,value=value,shape=s)
def translate(x,y,z,s):return transform('translate',[x,y,z],s)
def combine(op,*s):return dict(op=op,shapes=s)
def plan(s,mat):return dict(schema='bob.csg.1',units='m',shape=s,material=dict(baseColor=mat,metallic=.2,roughness=.65))
fixtures={
  'open-spherical-bowl':plan(combine('difference',combine('intersection',sph(.24),translate(0,0,-.12,box(.6,.6,.24))),sph(.20)),[.73,.54,.32]),
  'flanged-ring':plan(combine('difference',combine('union',cyl(.14,.20),translate(0,0,-.045,box(.58,.26,.05))),cyl(.30,.11)),[.24,.42,.58]),
  'rounded-cap':plan(combine('intersection',sph(.25),cyl(.30,.18)),[.32,.62,.34])
}
out=P/'output';out.mkdir(exist_ok=True)
def run(source):
    start=time.monotonic()
    p=subprocess.run(['node','--max-old-space-size=96',str(P/'geometry.mjs')],input=source,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=12,check=False)
    return p,round(time.monotonic()-start,3)
for name,obj in fixtures.items():
    src=json.dumps(obj,separators=(',',':'),sort_keys=True).encode();(out/(name+'.json')).write_bytes(src)
    p,duration=run(src)
    if p.returncode:raise RuntimeError(p.stderr.decode())
    v,f,m=verify(src,p.stdout);data=glb(v,f,obj);(out/(name+'.glb')).write_bytes(data);(out/(name+'.receipt.json')).write_bytes(p.stdout)
    p2,_=run(src);assert p2.returncode==0 and p2.stdout==p.stdout
    m.update(name=name,elapsed_s=duration,rss=p.stderr.decode().strip(),glb_sha256=hashlib.sha256(data).hexdigest())
    print(json.dumps(m),flush=True)
bad=[plan(combine('difference',box(1,1,1),box(2,2,2)),[.3,.3,.3]),plan(dict(op='run',code='synthetic'),[.2,.2,.2]),plan(box(0,1,1),[.2,.2,.2]),plan(combine('union',box(1,1,1),translate(2,0,0,box(1,1,1))),[.2,.2,.2])]
for i,obj in enumerate(bad):
    src=json.dumps(obj).encode();p,_=run(src)
    if p.returncode==0:
        try:verify(src,p.stdout)
        except ValueError:pass
        else:raise AssertionError(i)
    print('HELD',i,flush=True)
# Strict receipt mutation rejected independently
p=out/'flanged-ring.receipt.json';r=json.loads(p.read_bytes());r['triangles'][0]=r['triangles'][1]
try: verify((out/'flanged-ring.json').read_bytes(),json.dumps(r).encode())
except ValueError: print('HELD receipt tamper',flush=True)
else: raise AssertionError('tamper accepted')
