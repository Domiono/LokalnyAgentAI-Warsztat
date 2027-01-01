"""Actual State dispatch via private Linux runtime seam, pinned WASM; no production edit."""
import base64,copy,hashlib,json,sys,tempfile,shutil
from pathlib import Path
from launch import managed_gui_state
from gui import PhotoOnlyModel
import geometry_gui070 as g
from geometry_desktop_review070 import file_sha,Hold
from scene_render066 import scene
from assembly_review071 import compile_assembly
D=Path(__file__).parent
def box(d):return {'form':'box','op':'base','dimensions_cm':d,'center_cm':[0,0,0]}
def cyl(h,r,op='base'):return {'form':'cylinder','op':op,'dimensions_cm':[h,r,r],'center_cm':[0,0,0]}
def f(parts,m,lo,hi,holes,checks):return {'parts':parts,'material':m,'min_cm':lo,'max_cm':hi,'holes':holes,'checks':checks}
def hit(x,y,z,dist):return {'origin_cm':[x,y,z],'clear':False,'distance_cm':dist}
def clear(x,y,z):return {'origin_cm':[x,y,z],'clear':True,'distance_cm':0}
def p(n,o,piv,f):return {'name':n,'origin_cm':o,'pivot_cm':piv,'form':f}
base=f([box([50,28,5])],[20,12,4,0,70],[-25,-14,-2.5],[25,14,2.5],0,[hit(0,0,20,17.5)])
ann=f([cyl(14,9),cyl(18,5,'difference')],[60,66,70,80,30],[-9,-9,-7],[9,9,7],1,[clear(0,0,20),hit(7,0,20,13)])
A={'assembly':[p('panel',[0,0,2.5],[0,0,-2.5],base),p('holder_a',[-13,0,12],[0,0,-7],ann),p('holder_b',[13,0,12],[0,0,-7],ann)],'contacts':[{'lower':'panel','upper':'holder_a','samples_cm':[[-20,0,5],[-13,7,5],[-6,0,5]]},{'lower':'panel','upper':'holder_b','samples_cm':[[6,0,5],[13,7,5],[20,0,5]]}]}
B={'assembly':[p('disk',[0,0,2],[0,0,-2],f([cyl(4,17)],[45,45,46,80,44],[-17,-17,-2],[17,17,2],0,[hit(0,0,20,18)])),p('pocket',[0,0,10],[0,0,-6],f([box([24,18,12]),{'form':'box','op':'difference','dimensions_cm':[16,10,12],'center_cm':[0,0,5]}],[10,40,65,0,30],[-12,-9,-6],[12,9,6],0,[hit(0,0,20,21),hit(10,0,20,14)]))],'contacts':[{'lower':'disk','upper':'pocket','samples_cm':[[-8,0,4],[8,0,4],[0,6,4]]}]}
def held(f):
 try:f()
 except (ValueError,TypeError,KeyError):return
 raise AssertionError('unsafe accepted')
def action(s,n,x):return s.action('pilot070_geometry_'+n,x)
def draft(s,form):return action(s,'prepare',{'form':form})['token']
def select(s,t):
 r=action(s,'select',{'token':t,'confirmation':True});return r['token'],r['sha'],r
def do(s,n,form):
 t=draft(s,form);bad=copy.deepcopy(form);bad['assembly'][-1]['name']=bad['assembly'][0]['name'];held(lambda:draft(s,bad))
 # Foreign token and invalid offer must not clear current draft.
 held(lambda:select(s,'f'*64))
 r,h,report=select(s,t);assert report['assembly'] and s._geometry070_review._assembly_current
 review=s._geometry070_review;raw=review.artifact;initial=review._assembly_current;before={k:v for k,v in initial['receipts'].items()};tri,metrics,_=scene(raw)
 (D/(n+'.glb')).write_bytes(raw)
 name=form['assembly'][-1]['name']
 # Revision cannot use stale draft or replace other review on bad target.
 held(lambda:action(s,'revise',{'token':t,'name':name,'material':[90,40,20,0,50],'pivot_cm':[1,1,0],'confirmation':True}))
 held(lambda:action(s,'revise',{'token':r,'name':'foreign','material':None,'pivot_cm':[1,1,0],'confirmation':True}))
 q=action(s,'revise',{'token':r,'name':name,'material':[90,40,20,0,50],'pivot_cm':[1,1,0],'confirmation':True})['token']
 rr,hh,data=select(s,q);review=s._geometry070_review
 after=review._assembly_current['receipts'];assert all(before[k]==after[k] for k in before if k!=name) and before[name][0]!=after[name][0]
 changed=review.artifact;tr2,m2,_=scene(changed);assert len(tri)==len(tr2) and all(abs(x-y)<1e-6 for x,y in zip(metrics['lo']+metrics['hi'],m2['lo']+m2['hi']))
 held(lambda:action(s,'export',{'token':r,'sha':h,'confirmation':True}))
 z=action(s,'export',{'token':rr,'sha':hh,'confirmation':True});assert z['project_written'] is False and base64.b64decode(z['glb64'])==changed
 held(lambda:action(s,'export',{'token':rr,'sha':hh,'confirmation':True}))
 (D/(n+'_revision.glb')).write_bytes(changed)
 print('PASS State',n,'parts',len(form['assembly']),'triangles',len(tri),'original',h,'revision',hh,'unrelated receipts exact; stale/foreign held')
def main():
 node=Path(shutil.which('node')).resolve();script=Path(sys.argv[1]).resolve()
 with tempfile.TemporaryDirectory() as td:
  proj=Path(td)/'project';proj.mkdir();(proj/'keep.txt').write_bytes(b'preserved')
  s=managed_gui_state(PhotoOnlyModel(),proj,str(Path(td)/'memory.sqlite'),False)
  try:
   assert action(s,'status',{})=={'available':False,'enabled':False}
   g.install_runtime(s,node,file_sha(node),script);s._geometry070_fixture_idle=lambda:True
   assert action(s,'status',{})=={'available':True,'enabled':False}
   action(s,'enable',{'confirmation':True})
   do(s,'double_holder',A);do(s,'recess_disk',B)
   # Previous form remains authoritative and fully functional.
   old=copy.deepcopy(A['assembly'][0]['form']);t=draft(s,old);r,h,report=select(s,t);assert report['assembly'] is False
   action(s,'export',{'token':r,'sha':h,'confirmation':True})
   action(s,'disable',{'confirmation':True});assert action(s,'status',{})=={'available':True,'enabled':False}
   assert list(proj.iterdir())==[proj/'keep.txt'] and (proj/'keep.txt').read_bytes()==b'preserved'
   print('PASS unchanged old single-solid, default off and synthetic project')
  finally:s.m.db.close()
if __name__=='__main__':main()
