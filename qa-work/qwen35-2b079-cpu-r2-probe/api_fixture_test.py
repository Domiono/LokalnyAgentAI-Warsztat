"""Actual offline validator tests, no model/runtime/socket; synthetic source-derived only."""
import copy,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT));import api_contract as a
def mutate(x,path,value):
 q=copy.deepcopy(x);p=q
 for k in path[:-1]:p=p[k]
 if value is REMOVE:del p[path[-1]]
 else:p[path[-1]]=value
 return q
REMOVE=object()
def selftest():
 f=json.loads((ROOT/'api-fixture.json').read_text());assert f['status']=='SYNTHETIC_SOURCE_DERIVED_NOT_ACTUAL_RUNTIME_RESPONSE'
 b=f['expected_build'];path=pathlib.Path(f['synthetic_model_path']);v=f['version_line'].encode();count=0;good=0
 def held(fn):
  nonlocal count
  try:fn()
  except a.ContractError as e:assert e.stage and e.field;count+=1
  else:raise AssertionError('mutant accepted')
 assert a.decode_response(b'{"status":"ok"}','health')=={'status':'ok'};good+=1
 for bad in (b'{"status":"ok","status":"loading"}',b'{"v":NaN}',b'not-json',b' '*131073):held(lambda bad=bad:a.decode_response(bad,'health'))
 assert a.version_build(v)==b;good+=1
 for bad in [v.replace(b'13368',b'13367'),v.replace(b'7b923e60',b'abcdef12'),v.replace(b'7b923e60',b'7b923e6'),v+v,b'build 13368 commit 7b923e60\n']:held(lambda bad=bad:a.version_build(bad))
 assert a.health(200,f['health_ready']) is True and a.health(503,f['health_loading']) is False;good+=2
 for code,x in [(200,{}),(200,{'status':'loading'}),(200,{'status':True}),(200,{'status':'ok','extra':0}),(503,{}),(503,{'error':{'message':'Loading model','type':'unavailable_error','code':500}}),(500,f['health_ready'])]:held(lambda c=code,x=x:a.health(c,x))
 p=f['props'];r=a.props(200,p,path,b);assert r['context']==2048 and r['default_task_speculative_type']=='none' and r['build_info']==b;good+=1
 # R1's actual schema mismatch is explicitly caught by source-derived fixture; no legacy fallback.
 for k in ['params','n_ctx']:held(lambda k=k:a.props(200,mutate(p,['default_generation_settings',k],REMOVE),path,b))
 held(lambda:a.props(200,mutate(p,['default_generation_settings','speculative'],False),path,b))
 for k,value in [('n_ctx',3072),('n_ctx',True)]:held(lambda k=k,value=value:a.props(200,mutate(p,['default_generation_settings',k],value),path,b))
 for k,value in [('speculative.types',REMOVE),('speculative.types','draft-mtp'),('speculative.types',False),('seed',78),('seed',True),('temperature',1),('temperature',False),('temperature',REMOVE)]:held(lambda k=k,value=value:a.props(200,mutate(p,['default_generation_settings','params',k],value),path,b))
 for k,val in [('total_slots',2),('total_slots',True),('model_alias','wrong'),('model_path','/wrong'),('build_info','b13368-7b923e60f'),('chat_template',''),('chat_template',REMOVE),('chat_template_caps',[]),('endpoint_slots',True),('endpoint_props',True),('endpoint_metrics',True),('ui',True),('cors_proxy_enabled',True),('is_sleeping',True),('modalities',{'vision':False,'audio':False})]:held(lambda k=k,val=val:a.props(200,mutate(p,[k],val),path,b))
 for k in ['vision','video','audio']:held(lambda k=k:a.props(200,mutate(p,['modalities',k],True),path,b))
 assert a.token_count(200,f['input_tokens'],256)==100;good+=1
 for code,x in [(200,{'input_tokens':100}),(200,{'input_tokens':100,'object':'wrong'}),(200,{'input_tokens':True,'object':'response.input_tokens'}),(200,{'input_tokens':0,'object':'response.input_tokens'}),(200,{'input_tokens':1793,'object':'response.input_tokens'}),(200,dict(f['input_tokens'],extra=1)),(500,f['input_tokens'])]:held(lambda code=code,x=x:a.token_count(code,x,256))
 c=f['completion'];rr=a.completion(200,c,100,256,b);assert rr['actual_prompt_tokens']==100 and rr['actual_completion_tokens']==9 and rr['timings_present'] and not rr['tool_call_proposed'];good+=1
 # Timing object is optional by official stats.is_set; required inner fields when supplied, no missing-to-zero.
 z=mutate(c,['timings'],REMOVE);assert not a.completion(200,z,100,256,b)['timings_present'];good+=1
 for k,v in [('object','wrong'),('model','wrong'),('system_fingerprint','b13368-7b923e60f'),('created',True),('id',''),('choices',[]),('choices',[c['choices'][0],c['choices'][0]])]:held(lambda k=k,v=v:a.completion(200,mutate(c,[k],v),100,256,b))
 for k,v in [('index',True),('index',1),('finish_reason','unknown'),('finish_reason','tool_calls'),('message',None)]:held(lambda k=k,v=v:a.completion(200,mutate(c,['choices',0,k],v),100,256,b))
 for k,v in [('role','tool'),('content',REMOVE),('content',None),('content',[]),('reasoning_content',0),('reasoning_content',''),('tool_calls',[]),('tool_calls',False),('function_call',{})]:held(lambda k=k,v=v:a.completion(200,mutate(c,['choices',0,'message',k],v),100,256,b))
 for k,v in [('completion_tokens',257),('completion_tokens',True),('prompt_tokens',99),('prompt_tokens',1793),('total_tokens',108),('prompt_tokens_details',REMOVE),('prompt_tokens_details',{})]:held(lambda k=k,v=v:a.completion(200,mutate(c,['usage',k],v),100,256,b))
 for v in [REMOVE,False,1]:held(lambda v=v:a.completion(200,mutate(c,['usage','prompt_tokens_details','cached_tokens'],v),100,256,b))
 for k,v in [('cache_n',REMOVE),('cache_n',False),('cache_n',1),('prompt_n',99),('predicted_n',8),('draft_n',1),('draft_n_accepted',0),('prompt_ms',-1),('predicted_per_second',float('nan')),('prompt_per_token_ms',REMOVE)]:held(lambda k=k,v=v:a.completion(200,mutate(c,['timings',k],v),100,256,b))
 # Explicit optional reasoning/tool calls are validated, content only emitted from final answer.
 z=mutate(c,['choices',0,'message','reasoning_content'],'synthetic hidden');rr=a.completion(200,z,100,256,b);assert rr['reasoning_bytes']>0 and 'synthetic hidden' not in json.dumps(rr);good+=1
 z=mutate(c,['choices',0,'message','content'],'<think>synthetic hidden</think> final');rr=a.completion(200,z,100,256,b);assert rr['answer_withheld_reasoning_tag'] and rr['answer']=='' and 'synthetic hidden' not in json.dumps(rr);good+=1
 z=mutate(c,['choices',0,'message','tool_calls'],[{'type':'function','function':{'name':'synthetic','arguments':'{}'}}]);held(lambda:a.completion(200,z,100,256,b));z=mutate(z,['choices',0,'finish_reason'],'tool_calls');rr=a.completion(200,z,100,256,b);assert rr['tool_call_proposed'] and 'synthetic' not in json.dumps({'tool':rr['tool_call_proposed']});good+=1
 z=mutate(c,['choices',0,'finish_reason'],'length');assert a.completion(200,z,100,256,b)['finish_reason']=='length';good+=1
 # Schema diagnostics never expose model strings or path strings, only types/keys.
 schema=json.dumps(a.shape(p));assert 'synthetic-not-real' not in schema and '/synthetic/' not in schema and 'speculative.types' in schema
 assert 'Syntetyczna odpowiedź.' not in json.dumps(a.shape(c))
 print('PASS source-derived API positive variants='+str(good)+' negative mutation holds='+str(count)+'; actual model/runtime NOT run')
 return good,count
if __name__=='__main__':selftest()
