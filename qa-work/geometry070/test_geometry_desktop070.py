from pathlib import Path
import shutil,json,struct
import goal_contract068 as c
from geometry_form070 import compile_form
from geometry_desktop_review070 import Review,LocalRuntime,file_sha,Hold,sha
P=Path(__file__).parent
def part(f,o,d,center):return dict(form=f,op=o,dimensions_cm=d,center_cm=center)
def cyl(o,h,lo,hi,x=0,z=0):return part('cylinder',o,[h,lo,hi],[x,0,z])
def sphere(o,r,x=0):return part('sphere',o,[r,0,0],[x,0,0])
def ray(x,clear,d=0):return dict(origin_cm=[x,0,40],clear=clear,distance_cm=d)
def form(n):
 a=n.endswith('after');mat=[37,52,63,12,70]
 if n.startswith('ring'):
  return dict(parts=[cyl('base',12,20,20),cyl('difference',25,3,3,-8),cyl('difference',25,5 if a else 3,5 if a else 3,8)],material=mat,min_cm=[-20,-20,-6],max_cm=[20,20,6],holes=2,checks=[ray(-8,True),ray(8,True),ray(12,a,0 if a else 34)])
 if n.startswith('cup'):
  return dict(parts=[cyl('base',30,12,18),cyl('difference',28,8.5,14,0,4 if a else 2.5)],material=mat,min_cm=[-18,-18,-15],max_cm=[18,18,15],holes=0,checks=[ray(0,False,50 if a else 51.5)])
 if a:mat[4]=40
 return dict(parts=[sphere('base',15),sphere('union',12,12 if a else 18)],material=mat,min_cm=[-15,-15,-15],max_cm=[24 if a else 30,15,15],holes=0,checks=[ray(0,False,25)]+([ray(28,True)] if a else []))
def held(fn):
 try:fn()
 except (Hold,ValueError):return
 raise AssertionError('unsafe accepted')
def read(raw):
 n,k=struct.unpack_from('<I4s',raw,12);assert k==b'JSON';j=json.loads(raw[20:20+n]);nb,k=struct.unpack_from('<I4s',raw,20+n);assert k==b'BIN\0' and nb==len(raw)-28-n
 b=raw[28+n:];v=j['bufferViews'];positions=struct.unpack('<%df'%(v[0]['byteLength']//4),b[:v[0]['byteLength']]);indices=struct.unpack('<%dI'%(v[1]['byteLength']//4),b[v[1]['byteOffset']:]);return positions,indices,j['materials']
node=Path(shutil.which('node')).resolve();engine=P/'reference/geometry/geometry.mjs';runtime=LocalRuntime(node,file_sha(node),engine)
scope='a'*64;stale='b'*64
off=Review(runtime);v=Review(runtime,enabled=True)
for n in ('ring-before','ring-after','cup-before','cup-after','joined-before','joined-after'):
 f=form(n);outcome,checks,summary=compile_form(f);assert c.canonical(outcome['geometry']).encode()==(P/'reference/geometry-native'/f'{n}.json').read_bytes(),n
 held(lambda:off.offer(f,scope,True));t,_=v.offer(f,scope,True);held(lambda:v.select(t,stale,explicit=True,confirmed_idle=lambda:True))
 t,_=v.offer(f,scope,True);held(lambda:v.select(t,scope,explicit=True,confirmed_idle=lambda:False))
 t,_=v.offer(f,scope,True);tok,h,png,proof=v.select(t,scope,explicit=True,confirmed_idle=lambda:True)
 assert png.startswith(b'\x89PNG\r\n\x1a\n') and not proof['model_invoked'] and not proof['source_written']
 grant=v.begin_export(tok,h,scope,True);raw=v.consume_export(grant,scope,True);assert sha(raw)==h and raw[:4]==b'glTF';held(lambda:v.consume_export(grant,scope,True))
 # Compare actual JVM GLB generated in independent Java verifier from Node binary, not a copied fixture.
 import subprocess
 rr=subprocess.run([str(node),str(engine),'--binary'],input=c.canonical(outcome['geometry']).encode(),capture_output=True,check=True)
 scratch=P/'runtime-test';scratch.mkdir(exist_ok=True);source=scratch/'source.json';binfile=scratch/'receipt.bin';glb=scratch/'jvm.glb';source.write_bytes(c.canonical(outcome['geometry']).encode());binfile.write_bytes(rr.stdout);glb.unlink(missing_ok=True)
 m=outcome['geometry']['material'];subprocess.run(['java','-cp',str(P/'classes'),'pl.localagent.ai.GeometryHost070',str(source),str(binfile),str(glb),*[str(x) for x in m['baseColor']+[m['metallic'],m['roughness']]]],check=True,capture_output=True)
 assert read(raw)==read(glb.read_bytes()),n
 print('EXACT form source and Node/independent Python/JVM GLB numeric parity',n,h,'preview',sha(png),'one-use export; off/stale/idle/replay held')
print('Actual local Linux desktop host; not Windows native UI.')
