"""Read-only recognition baseline from released pure request parsers, no dispatch.
This does not simulate full ChatAgent state or model; no prior anchor is fabricated.
"""
import argparse,json,pathlib,sys,socket,subprocess,hashlib,time
LABELS=tuple("TRWPAGMU")
D=pathlib.Path(__file__).parent
# Caller binds exact root-reviewed blind file hash; no old corpus reuse.
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def run(source,blind,lock):
 sys.dont_write_bytecode=True;sys.path.insert(0,str(source))
 def blocked(*a,**k):raise RuntimeError('baseline must not access network or spawn')
 socket.socket.connect=blocked;socket.create_connection=blocked;subprocess.Popen=blocked
 import intent_audit066 as old,chat_agent,natural_chat,creative_intent,app_intent069,goal_flow068,public_web,current_research066,research,coding_goal_host068,conversation_failure070
 import native_compose_intent069,native_timer_intent069,native_calc_intent069,native_form_intent069
 def creative_label(t):return 'G' if creative_intent.explicit_creative(t)=='model3d' else 'M'
 def old_label(t):
  label,evidence=old.route(t);return {'A':'T','B':'W','C':'R','D':'P','E':creative_label(t),'F':'U'}[label],list(evidence)
 def broad(t):return {'chat':'T','writing':'T','diagnosis':'R','programming':'P','model3d':'G','material':'M','image':'M','image_real':'M'}.get(chat_agent.intent(t),'U')
 def current(t):
  if old.sensitive(t) or old.scrub(t)!=t or old.combined_risk(t):return 'U','legacy risk guard'
  for module in (native_compose_intent069,native_timer_intent069,native_calc_intent069,native_form_intent069):
   x=module.request(t,None)
   if x is not None:
    mode=x[0] if isinstance(x,tuple) else x.kind
    return ('U' if mode.startswith('hold') else 'T' if mode in ('info','build_info','install_info') else 'A'),module.__name__+'.request:'+mode
  x=app_intent069.classify(t,None)
  if x is not None:return ('U' if x in ('hold','missing') else 'T' if x in ('generic_info','docx_info','build_info','install_info') else 'A'),'app_intent069.classify:'+x
  g=goal_flow068.interpret(t)
  if g is not None:return ('U' if g.mode=='hold' else 'R'),'goal_flow068.interpret:'+g.mode
  a,why=old_label(t)
  if a!='U':return a,'intent_audit066.route'
  if conversation_failure070.unresolved_reference(t):return 'U','unresolved reference, no verified prior anchor'
  q=public_web.wants_web(t)
  if q in ('read','navigate'):return 'W','public_web.wants_web:'+q
  q=current_research066.request(t)
  if q is not None:return ('W' if q else 'U'),'current_research066.request'
  q=research.explicit_read_query(t)
  if q is not None:return ('W' if q else 'U'),'research.explicit_read_query'
  t0=chat_agent.intent(t);authority=coding_goal_host068.authority(t,t0)
  if authority is not None:return ('P' if authority else 'R'),'coding_goal_host068.authority'
  if t0=='chat' and research.query(t) is not None:return 'W','research.query'
  return broad(t),'chat_agent.intent fallback'
 must=sha(blind)==lock
 if not must:raise RuntimeError('blind lock')
 cases=json.loads(pathlib.Path(blind).read_text());rows=[];start=time.monotonic()
 for c in cases:
  assert set(c)=={'id','group_id','context','text','domain'};t=c['text'];a,e=old_label(t);b,why=current(t);raw=broad(t)
  rows.append({'id':c['id'],'audit066':a,'audit_evidence':e,'current_parser':b,'current_evidence':why,'intent_fallback':raw,'context_consumed':False})
 return {'schema':'released070_pure_parser_baseline_no_dispatch','rows':rows,'elapsed_ms':(time.monotonic()-start)*1000,'requests_sha256':lock,'source_files':{n:sha(source/n) for n in ('intent_audit066.py','chat_agent.py','goal_flow068.py','app_intent069.py','native_compose_intent069.py','native_form_intent069.py','native_calc_intent069.py','native_timer_intent069.py','coding_goal_host068.py','research.py','public_web.py','current_research066.py','conversation_failure070.py','creative_intent.py')},'authority':False,'execution':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source');p.add_argument('blind');p.add_argument('sha256');p.add_argument('output');a=p.parse_args();pathlib.Path(a.output).write_text(json.dumps(run(pathlib.Path(a.source).resolve(),pathlib.Path(a.blind),a.sha256),ensure_ascii=False,indent=2)+'\n')
