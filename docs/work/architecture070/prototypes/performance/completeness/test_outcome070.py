"""Actual synthetic typed receipt/goal completeness experiment. No free-text parser claims."""
import tempfile,hashlib,copy,json,struct,zlib,wave,csv,io,time
from pathlib import Path
from types import SimpleNamespace
import outcome070 as o
from cases import CASES
import png_info052,wav_check055,csv_check053,json_keys052
from program_adapters import safe_path
def sha(x):return hashlib.sha256(x).hexdigest()
def png(w,h):
 def ch(t,d):return struct.pack('>I',len(d))+t+d+struct.pack('>I',zlib.crc32(t+d))
 return b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+ch(b'IDAT',zlib.compress((b'\0'+b'\x00\x90\x20'*w)*h))+ch(b'IEND',b'')
def fixtures(root,other):
 root.mkdir();other.mkdir()
 (root/'przod.png').write_bytes(png(24,16));(root/'tyl.png').write_bytes(png(12,8));(other/'outside.png').write_bytes(png(50,50))
 (root/'link.png').symlink_to(other/'outside.png')
 with wave.open(str(root/'sekundka.wav'),'wb') as f:f.setparams((2,2,16000,16000,'NONE','not compressed'));f.writeframes(b'\0\0\0\0'*16000)
 (root/'metryka.csv').write_text('one,two,three\na,1,2\nb,3,4\nc,5,6\n',encoding='utf-8')
 (root/'ustawienia-2.json').write_text('{"x":1,"x":2}',encoding='utf-8')
def snapshot(root):
 return {p.relative_to(root).as_posix():sha(p.read_bytes()) for p in root.rglob('*') if p.is_file() and not p.is_symlink()}
def spec(text,mode,obs,criteria,project):
 if mode is None:return None
 return {'goal_sha':sha(text.encode()),'project':project,'outcome':mode,'observations':[dict(zip(('id','path','tool','metric'),x)) for x in obs],'criteria':[dict(zip(('lhs','relation','rhs'),x)) for x in criteria]}
def actual_values(path,tool):
 b=path.read_bytes()
 if tool=='png':return {'wymiary':list(struct.unpack('>II',b[16:24]))}
 if tool=='wav':
  with wave.open(str(path),'rb') as f:return {'kanały':[f.getnchannels()],'Hz':[f.getframerate()]}
 if tool=='csvstructure':
  r=list(csv.reader(io.StringIO(b.decode())));return {'kolumny':[len(r[0])],'rekordy':[len(r)-1]}
 if tool=='json':
  n=0
  def pairs(p):
   nonlocal n
   seen=set()
   for k,v in p:
    if k in seen:n+=1
    seen.add(k)
   return None
  json.loads(b,object_pairs_hook=pairs);return {'powtórzone klucze':[n]}
 raise ValueError('tool')
def run():
 started=time.perf_counter();records=[];mutations=[];calls=0
 with tempfile.TemporaryDirectory(prefix='bob-outcome-') as td:
  root=Path(td)/'scope';other=Path(td)/'outside';fixtures(root,other);before=snapshot(root);outside=snapshot(other)
  pid=sha(str(root.resolve()).encode());w=SimpleNamespace(root=root,read=lambda p:safe_path(root,p).read_text(encoding='utf-8'))
  def authorize(project,paths):
   if project!=pid:return False
   try:return all(safe_path(root,p).is_file() for p in paths)
   except (ValueError,OSError):return False
  def call(s):
   nonlocal calls
   assert s['effect']=='local_read';p=s['args']['path'];path=safe_path(root,p);old=sha(path.read_bytes());calls+=1
   text={'png':png_info052.run,'wav':wav_check055.run,'csvstructure':csv_check053.run,'json':json_keys052.run}[s['tool']](w,p)
   assert sha(path.read_bytes())==old
   return o.c.step_result(s,'verified',{'step_sha':o.c.digest(s),'source_sha':old,'report_sha':o.c.digest(text)},text)
  def verify(s,r):
   try:
    p=safe_path(root,s['args']['path']);e=r['evidence']
    if set(e)!={'step_sha','source_sha','report_sha'} or e['step_sha']!=o.c.digest(s) or e['source_sha']!=sha(p.read_bytes()) or e['report_sha']!=o.c.digest(r['message']):return False
    return all(o.read_values(s['tool'],metric,s['args']['path'],r['message'])==expected for metric,expected in actual_values(p,s['tool']).items())
   except (ValueError,OSError,KeyError,TypeError):return False
  baseline=None
  for name,text,mode,obs,criteria,selected,expected in CASES:
   # Simulated host-confirmed typed slots, not free-text inference or model authority.
   trusted=spec(text,mode,obs,criteria,pid);proposal=copy.deepcopy(trusted)
   pre_calls=calls;prepared=o.prepare(trusted,selected,proposal,authorize)
   if expected is None:
    assert prepared['status']=='needs_input' and calls==pre_calls
    records.append({'case':name,'text':text,'status':'held','missing':prepared['missing'],'calls':0});continue
   assert prepared['status']=='ready'
   steps=prepared['binding']['plan']['steps'];results={s['id']:call(s) for s in steps}
   done=o.finalize(prepared,trusted,selected,results,verify,authorize)
   assert done['status']=='verified'
   if mode=='compare':assert done['all_met'] is expected
   else:assert done['values']=={'p':[24,16]}
   if name.startswith('ok_dedup'):assert calls-pre_calls==1
   records.append({'case':name,'text':text,'status':'verified','calls':calls-pre_calls,'outcome':done,'actual_reports':[v['message'] for v in results.values()]})
   if name=='ok_mixed':baseline=(prepared,trusted,selected,results)
  # Fresh mutation tests against exact host signed-equivalent prepared binding; no calls on damage.
  pre,trust,selected,results=baseline;count=calls
  def rejected(name,test):
   assert test and calls==count;mutations.append(name)
  p=copy.deepcopy(trust);p['outcome']='observe';p['criteria']=[]
  rejected('model_downgrades_comparison',o.prepare(trust,selected,p,authorize)['status']=='needs_input')
  p=copy.deepcopy(trust);p['observations'][0]['path']='tyl.png'
  rejected('model_substitutes_path',o.prepare(trust,selected,p,authorize)['status']=='needs_input')
  p=copy.deepcopy(trust);p['criteria'][0]['rhs']={'literal':[25,16]}
  rejected('model_substitutes_target',o.prepare(trust,selected,p,authorize)['status']=='needs_input')
  p=copy.deepcopy(pre);p['binding']['spec']['criteria']=[];p['binding_sha']=o.c.digest(p['binding'])
  rejected('forged_binding_even_rehashed',o.finalize(p,trust,selected,results,verify,authorize)['status']=='inconclusive')
  p=copy.deepcopy(pre);p['binding']['plan']['steps'].pop();p['binding']['plan']['plan_sha']=o.c.digest({k:v for k,v in p['binding']['plan'].items() if k!='plan_sha'});p['binding_sha']=o.c.digest(p['binding'])
  rejected('dropped_clause_even_rehashed',o.finalize(p,trust,selected,results,verify,authorize)['status']=='inconclusive')
  p=copy.deepcopy(results);p.pop(next(iter(p)))
  rejected('missing_receipt',o.finalize(pre,trust,selected,p,verify,authorize)['status']=='inconclusive')
  p=copy.deepcopy(results);s=next(iter(p));p[s]['status']='failed'
  rejected('unverified_receipt',o.finalize(pre,trust,selected,p,verify,authorize)['status']=='inconclusive')
  p=copy.deepcopy(results);s=next(iter(p));p[s]['message']=p[s]['message'].replace('24 × 16','25 × 16');p[s]['evidence']['report_sha']=o.c.digest(p[s]['message'])
  rejected('forged_report_value_even_rehashed',o.finalize(pre,trust,selected,p,verify,authorize)['status']=='inconclusive')
  p=copy.deepcopy(trust);p['project']='a'*64
  rejected('changed_project',o.finalize(pre,p,selected,results,verify,authorize)['status']=='inconclusive')
  saved=(root/'przod.png').read_bytes();(root/'przod.png').write_bytes(png(25,16))
  rejected('changed_source_after_receipt',o.finalize(pre,trust,selected,results,verify,authorize)['status']=='inconclusive')
  (root/'przod.png').write_bytes(saved)
  rejected('missing_scope_confirmation',o.finalize(pre,trust,selected,results,verify,lambda *_:False)['status']=='inconclusive')
  assert snapshot(root)==before and snapshot(other)==outside and (root/'link.png').is_symlink()
 out={'cases':len(records),'verified':sum(x['status']=='verified' for x in records),'held_zero_calls':sum(x['status']=='held' for x in records),'actual_adapter_calls':calls,'mutations_rejected_zero_calls':mutations,'source_unchanged':True,'outside_unchanged':True,'elapsed_s':time.perf_counter()-started,'status':'HOLD','records':records}
 Path('result.json').write_text(json.dumps(out,ensure_ascii=False,indent=2));print(json.dumps({k:v for k,v in out.items() if k!='records'},indent=2))
if __name__=='__main__':run()
