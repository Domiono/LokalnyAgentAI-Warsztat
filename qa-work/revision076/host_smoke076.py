"""Fresh actual subprocess+HTTP contract, same child fixture; no Chromium claim."""
import pathlib,tempfile,os,sys,json,copy,hashlib,sqlite3
from contextlib import closing
from host import server,stop,api,cases
import program_backend071 as backend
import goal_contract068 as contract
def call(url,route,data,code=200):
 v,b=api(url,route,data);assert v==code,(route,v);return json.loads(b)
def count(db):
 with closing(sqlite3.connect(str(db),timeout=10)) as c:return c.execute('SELECT COUNT(*) FROM chat_media').fetchone()[0]
def main():
 native='--native-dpapi' in sys.argv
 if native:assert sys.platform=='win32'
 fixture_root=os.environ.get('BOB_REVISION076_FIXTURE_ROOT')
 if native:assert fixture_root,'owned fixture root missing'
 if fixture_root:assert pathlib.Path(fixture_root).resolve(strict=True).is_dir()
 with tempfile.TemporaryDirectory(dir=fixture_root) as td:
  w=pathlib.Path(td).resolve();project=w/'project';project.mkdir();(project/'original.txt').write_bytes(b'unchanged');db=w/'memory.db';key=os.urandom(32)
  p,url=server(project,db,key,native)
  try:
   call(url,'pilot070_program_enable',{'confirmation':True});old=call(url,'pilot070_program_prepare',{'objective':cases['goal']});assert old['graph_sha']==contract.digest(cases['graph'])
   before=old['history'];epoch=old['chat_epoch068'];d={'epoch':epoch,'program_token':old['token'],'graph_sha':old['graph_sha']}
   v=call(url,'pilot076_revision_begin',{**d,'correction':cases['first_correction'],'mode':'local_only','confirmation':True});f=next(x for x in v['fields'] if x['path']==['nodes',0,'max'])
   edits=[{'field':f['id'],'old':'600','new':cases['final_max']}];q={**d,'revision_token':v['token'],'correction':cases['first_correction'],'mode':'local_only','edits':edits}
   rr=call(url,'pilot076_revision_review',q);assert count(db)==0
   call(url,'pilot076_revision_commit',{**q,'review_sha':rr['review_sha'],'confirmation':False},400);assert count(db)==0
   now=call(url,'pilot076_revision_commit',{**q,'review_sha':rr['review_sha'],'confirmation':True});assert now['status']=='advisory_only' and now['source_created'] is False
   expect=copy.deepcopy(cases['graph']);expect['nodes'][0]['max']=cases['final_max'];assert now['graph_sha']==contract.digest(expect)
   assert now['history'][:-2]==before and count(db)==0
   prepared=call(url,'pilot070_program_select',{'token':now['token'],'graph_sha':now['graph_sha'],'confirmation':True});assert prepared['saved'] is False and count(db)==0
   kept=call(url,'pilot070_program_keep',{'token':prepared['token'],'source_sha':prepared['source_sha'],'confirmation':True});assert kept['status']=='source_ready' and kept['executed'] is False
   code,raw=api(url,'pilot070_program_download',{'id':kept['id']});assert code==200 and backend.source_goal(raw)==expect and backend.valid_archive(raw,kept['anchor']) and count(db)==1
  finally:stop(p,expected=1)
  assert p.poll()==0
  p,url=server(project,db,key,native)
  try:assert api(url,'pilot070_program_download',{'id':kept['id']})==(200,raw)
  finally:stop(p,expected=0)
  assert p.poll()==0
  assert (project/'original.txt').read_bytes()==b'unchanged'
  proof={'actual_child_http':True,'native_dpapi':native,'fixture_model_calls':1,'inference':False,'source_sha':hashlib.sha256(raw).hexdigest(),'source_kind':kept['anchor']['kind'],'source_bytes':len(raw),'unchanged_project':True,'restart_exact':True,'prekeep_media':0,'postkeep_media':1,'no_execution':True,'no_browser':True,'owned_child_reaped':True}
 assert not pathlib.Path(td).exists(),'fixture temp remains after cleanup'
 print(json.dumps({**proof,'fixture_temp_absent':True},ensure_ascii=False,sort_keys=True))
if __name__=='__main__':main()
