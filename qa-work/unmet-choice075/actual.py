"""Actual State, fresh synthetic unresolved goals, no model/network/process."""
import os,sys,json,tempfile,hashlib,copy
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[2]; B=ROOT/'bob-python';sys.path.insert(0,str(B))
import agent,gui,unfulfilled_goal073 as f
def audit(event,args):
 if event in ('socket.connect','socket.getaddrinfo','socket.gethostbyname','socket.gethostbyaddr','socket.getnameinfo','subprocess.Popen','os.system','os.exec','os.spawn'):raise AssertionError('no external model/tool process or network')
sys.addaudithook(audit)
def raw(st):return st.chat.db.execute("SELECT m.id,m.role,m.content,m.context_reset,a.detail FROM chat_messages m LEFT JOIN chat_anchors a ON a.message_id=m.id ORDER BY m.id").fetchall()
def other(st):return st.chat.db.execute("SELECT name,value FROM chat_options ORDER BY name").fetchall()
def view(st):return st.action('chat_history',{})['history'][-1].get('unmet_choice075')
def chosen(st,payload):return st.action('chat_unmet_choice075',payload)
def held(st,payload):
 before=raw(st);opts=other(st)
 try:chosen(st,payload)
 except ValueError:return raw(st)==before and other(st)==opts
 raise AssertionError('stale or invalid choice executed')
out=[]
for case in json.loads((Path(__file__).parent/'locked.json').read_text()):
 with tempfile.TemporaryDirectory() as td:
  p=Path(td)/'scope';p.mkdir();(p/'neutral.txt').write_bytes(b'synthetic scope\n');db=Path(td)/'memory.sqlite'
  def reopen(path=p):return gui.State(agent.Workspace(path),agent.Memory(str(db)),gui.PhotoOnlyModel(),False)
  st=reopen()
  reads=[];inv=[]
  def observe(st):
   rr=st.w.read;li=st.w.list_inventory
   def read(path,*a,**kw):reads.append(path);return rr(path,*a,**kw)
   def inventory(*a,**kw):inv.append(1);return li(*a,**kw)
   st.w.read=read;st.w.list_inventory=inventory
  observe(st)
  def send(q):return st.action('chat_send',{'text':q})
  first=send(case['goal']);assert f.NOTICE==first['answer'],(case['id'],first['answer'])
  second=send(case['follow']);v=view(st)
  assert v and v['state']=='choice' and v['goal']==case['goal'] and v['current']==case['follow'],(case['id'],second['answer'],v)
  assert view(st)==v
  payload={'token':v['token'],'choice':case['action'],'confirmation':True,'draft':'','turn_epoch068':v['epoch']}
  before=raw(st);opts=other(st);before_reads=len(reads);before_inv=len(inv)
  if case.get('new_goal'):
   res=send(case['new_goal']);assert st.chat.last_anchor()['exact_n067']=='45';assert held(st,payload);assert raw(st)[:len(before)]==before
  elif case.get('foreign'):
   st.m.db.close();other_p=Path(td)/'foreign';other_p.mkdir();st=reopen(other_p);observe(st)
   assert view(st) is None and held(st,payload) and raw(st)==before
  elif case.get('clear_recreate'):
   st.action('chat_clear',{});send(case['goal']);send(case['follow']);new=view(st);assert new['token']!=v['token'] and held(st,payload)
   assert view(st)==new
  elif case.get('draft'):
   assert held(st,{**payload,'draft':case['draft']}) and view(st)==v
  elif case.get('peer_review'):
   st._public070_host_key_provider=lambda *a:b'q'*32
   st.action('pilot070_public_enable',{'confirmation':True})
   review=st.action('pilot070_public_prepare',{'url_a':'https://example.org/a','url_b':'https://example.org/b','topic':'syntetyczny parametr','phrase':'próbka','measure_before':'','measure_unit':'','measure_after':''})
   assert review['status']=='review' and review['network_started'] is False
   owner=st.chat._public_ui070.review;assert held(st,payload) and st.chat._public_ui070.review is owner and owner.token==review['token'] and raw(st)==before
   assert view(st) is None
   st.action('pilot070_public_discard',{'token':review['token'],'confirmation':True})
   assert held(st,payload)
   fresh=view(st);assert fresh and fresh['token']!=v['token']
   # Earlier numeric provenance must not accept bool=0 equality.
   first_id=before[1][0];old_anchor=before[1][-1]
   malformed=json.loads(old_anchor);malformed[f.KEY]['depth']=False
   st.chat.db.execute("UPDATE chat_anchors SET detail=? WHERE message_id=?",(json.dumps(malformed),first_id));st.chat.db.commit()
   assert view(st) is None
   st.chat.db.execute("UPDATE chat_anchors SET detail=? WHERE message_id=?",(old_anchor,first_id));st.chat.db.commit()
   assert raw(st)==before
  else:
   result=chosen(st,payload);after=raw(st)
   assert result['chat_epoch068']==v['epoch']+1==st.chat.browser_epoch068
   assert result['choice075']==case['action'] and len(after)==len(before) and after[:-1]==before[:-1] and after[-1][:-1]==before[-1][:-1]
   a=json.loads(after[-1][-1]);old=json.loads(before[-1][-1]);assert {k:v for k,v in a.items() if k!=f.DECISION}==old
   assert other(st)==opts and len(reads)==before_reads and len(inv)==before_inv
   assert held(st,payload) and view(st)['state']==('selected' if case['action']=='continue' else 'discarded')
   if case.get('restart') or case['action']=='discard':
    st.m.db.close();st=reopen();observe(st)
    assert raw(st)==after and held(st,payload) and view(st)['state']==('selected' if case['action']=='continue' else 'discarded')
   if case.get('after'):
    res=send(case['after'])
    assert raw(st)[:len(after)]==after
    if case['action']=='continue':assert case['goal'] in res['answer'] and f.verified_context(f.rows(st.chat),st.chat.project_key())['confirmed']==[case['follow']]
    else:assert case['goal'] not in res['answer'] and f.MISSING==res['answer']
  assert (p/'neutral.txt').read_bytes()==b'synthetic scope\n' and list(p.iterdir())==[p/'neutral.txt']
  out.append({'id':case['id'],'expected':case['expected'],'verified':True,'decision_no_source_reads':len(reads)==before_reads,'decision_no_inventory':len(inv)==before_inv,'history_rows':len(raw(st))})
  st.m.db.close()
print(json.dumps(out,ensure_ascii=False,indent=2))
