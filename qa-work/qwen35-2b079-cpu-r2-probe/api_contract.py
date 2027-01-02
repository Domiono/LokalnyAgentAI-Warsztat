"""Source-derived exact b13368 response contracts; never return raw schema diagnostic values."""
import hashlib,json,math,pathlib,re
COMMIT='7b923e60af99239b876f33c192b736623ab573cf'
ALIAS='qwen35-2b-approved'
CTX=2048
class ContractError(ValueError):
 def __init__(self,stage,field):
  self.stage=stage;self.field=field;super().__init__(stage+':'+field)
def need(x,stage,field):
 if not x:raise ContractError(stage,field)
def obj(x,stage,field):
 need(type(x) is dict,stage,field);return x
def key(x,k,typ,stage,field=''):
 obj(x,stage,field or 'root');path=(field+'.' if field else '')+k
 need(k in x and type(x[k]) is typ,stage,path);return x[k]
def exact_keys(x,keys,stage,field='root'):need(type(x) is dict and set(x)==set(keys),stage,field+'.keys')
def numeric(x):return type(x) in (int,float) and math.isfinite(x)
def decode_response(raw,stage):
 need(type(raw) is bytes and len(raw)<=128*1024,stage,'json_byte_bound')
 def pairs(items):
  x={}
  for k,v in items:
   if k in x:raise ValueError('duplicate key')
   x[k]=v
  return x
 try:return json.loads(raw,object_pairs_hook=pairs,parse_constant=lambda k:(_ for _ in ()).throw(ValueError('nonfinite')))
 except (ValueError,TypeError):raise ContractError(stage,'json_body') from None
def version_build(raw):
 # common/build-info.cpp.in: exact version: <version> (build <N>, commit <commit>) line.
 stage='runtime_version';need(type(raw) is bytes and len(raw)<=512*1024,stage,'bytes')
 hits=re.findall(rb'^version: [^\r\n]+ \(build ([0-9]+), commit ([0-9a-f]{8,40})\)\r?$',raw,re.M)
 need(len(hits)==1,stage,'version_line')
 build,actual_commit=hits[0];need(build==b'13368' and COMMIT.startswith(actual_commit.decode('ascii')),stage,'build_commit')
 return 'b13368-'+actual_commit.decode('ascii')
def build_ok(v):
 return type(v) is str and re.fullmatch(r'b13368-[0-9a-f]{8,40}',v) is not None and COMMIT.startswith(v.split('-',1)[1])
def shape(x,depth=0):
 # Never include value text, numbers, paths, prompts, tool arguments, or hidden reasoning.
 if depth>=5:return type(x).__name__
 if type(x) is dict:
  out={}
  for k in sorted(x.keys())[:96]:
   label=k if type(k) is str and re.fullmatch(r'[A-Za-z0-9_.-]{1,80}',k) else 'invalid_key_'+hashlib.sha256(str(k).encode()).hexdigest()[:16]
   out[label]=shape(x[k],depth+1)
  return {'type':'dict','key_types':out,'key_count':len(x)}
 if type(x) is list:return {'type':'list','length':len(x),'item_types':[shape(v,depth+1) for v in x[:2]]}
 return type(x).__name__
def health(code,x):
 stage='health'
 if code==503:
  exact_keys(x,['error'],stage);e=key(x,'error',dict,stage);exact_keys(e,['message','type','code'],stage,'error')
  need(key(e,'message',str,stage,'error')=='Loading model' and key(e,'type',str,stage,'error')=='unavailable_error' and key(e,'code',int,stage,'error')==503,stage,'loading')
  return False
 need(code==200,stage,'http_status');exact_keys(x,['status'],stage);need(key(x,'status',str,stage)=='ok',stage,'status');return True
def props(code,x,model,expected_build):
 stage='props';need(code==200,stage,'http_status');obj(x,stage,'root')
 g=key(x,'default_generation_settings',dict,stage);exact_keys(g,['params','n_ctx'],stage,'default_generation_settings')
 p=key(g,'params',dict,stage,'default_generation_settings')
 need(key(g,'n_ctx',int,stage,'default_generation_settings')==CTX,stage,'context_value')
 need(key(p,'speculative.types',str,stage,'default_generation_settings.params')=='none',stage,'default_task_speculative_type')
 need(key(p,'seed',int,stage,'default_generation_settings.params')==77,stage,'seed')
 temp=p.get('temperature');need(numeric(temp) and temp==0,stage,'temperature')
 need(key(x,'total_slots',int,stage)==1,stage,'total_slots_value')
 need(key(x,'model_alias',str,stage)==ALIAS,stage,'alias_value')
 path=key(x,'model_path',str,stage)
 need(pathlib.Path(path).resolve()==model.resolve(),stage,'model_path_value')
 build=key(x,'build_info',str,stage);need(build_ok(expected_build) and build==expected_build,stage,'actual_version_build_match')
 m=key(x,'modalities',dict,stage);exact_keys(m,['vision','video','audio'],stage,'modalities')
 for k in ('vision','video','audio'):need(key(m,k,bool,stage,'modalities') is False,stage,'modalities.'+k+'_disabled')
 for k in ('endpoint_slots','endpoint_props','endpoint_metrics','ui','cors_proxy_enabled','is_sleeping'):
  need(key(x,k,bool,stage) is False,stage,k+'_disabled')
 template=key(x,'chat_template',str,stage);need(bool(template) and len(template.encode())<=128*1024,stage,'selected_template_nonempty')
 key(x,'chat_template_caps',dict,stage)
 return {'context':CTX,'slots':1,'default_task_speculative_type':'none','build_info':build,'vision':False,'video':False,'audio':False,'selected_chat_template_sha256':hashlib.sha256(template.encode()).hexdigest(),'seed':77,'temperature':0,'ui':False,'cors_proxy_enabled':False}
def token_count(code,x,max_tokens):
 stage='input_tokens';need(code==200,stage,'http_status');exact_keys(x,['input_tokens','object'],stage)
 need(key(x,'object',str,stage)=='response.input_tokens',stage,'object_value')
 n=key(x,'input_tokens',int,stage);need(0<n<=CTX-max_tokens,stage,'actual_input_context_bound');return n
def completion(code,x,counted,cap,expected_build):
 stage='completion';need(code==200,stage,'http_status');obj(x,stage,'root')
 need(key(x,'object',str,stage)=='chat.completion',stage,'object_value')
 need(key(x,'model',str,stage)==ALIAS,stage,'alias_value')
 need(key(x,'system_fingerprint',str,stage)==expected_build,stage,'build_fingerprint')
 need(bool(key(x,'id',str,stage)),stage,'id_nonempty');need(key(x,'created',int,stage)>=0,stage,'created_value')
 cs=key(x,'choices',list,stage);need(len(cs)==1,stage,'one_choice');c=obj(cs[0],stage,'choices[0]');need(key(c,'index',int,stage,'choices[0]')==0,stage,'choice_index')
 reason=key(c,'finish_reason',str,stage,'choices[0]');need(reason in ('stop','length','tool_calls'),stage,'finish_reason_value')
 msg=key(c,'message',dict,stage,'choices[0]');need(key(msg,'role',str,stage,'message')=='assistant',stage,'role')
 content=key(msg,'content',str,stage,'message');need(len(content.encode())<=16384,stage,'answer_length')
 reasoning=''
 if 'reasoning_content' in msg:
  reasoning=key(msg,'reasoning_content',str,stage,'message');need(0<len(reasoning.encode())<=16384,stage,'reasoning_length')
 tools=[]
 need('function_call' not in msg,stage,'legacy_function_call_absent')
 if 'tool_calls' in msg:
  tools=key(msg,'tool_calls',list,stage,'message');need(0<len(tools)<=64,stage,'tool_calls_nonempty_bounded')
  for t in tools:
   obj(t,stage,'tool_calls[]');need(key(t,'type',str,stage,'tool_calls[]')=='function',stage,'tool_type')
   f=key(t,'function',dict,stage,'tool_calls[]');key(f,'name',str,stage,'function');key(f,'arguments',str,stage,'function')
   if 'id' in t:need(bool(key(t,'id',str,stage,'tool_calls[]')),stage,'tool_id_nonempty')
 need(reason!='tool_calls' or bool(tools),stage,'tool_finish_consistency');need(reason!='stop' or not tools,stage,'stop_tool_consistency')
 u=key(x,'usage',dict,stage);n=key(u,'completion_tokens',int,stage,'usage');p=key(u,'prompt_tokens',int,stage,'usage')
 need(0<=n<=cap and 0<p<=CTX-cap and p+n<=CTX,stage,'usage_context_output_bound')
 need(key(u,'total_tokens',int,stage,'usage')==p+n,stage,'usage_total_value');need(p==counted,stage,'tokenizer_count_equality')
 details=key(u,'prompt_tokens_details',dict,stage,'usage');need(key(details,'cached_tokens',int,stage,'usage.prompt_tokens_details')==0,stage,'usage_cache_zero')
 timed=False
 if 'timings' in x:
  t=key(x,'timings',dict,stage);timed=True
  for k,v in [('cache_n',0),('prompt_n',p),('predicted_n',n)]:need(key(t,k,int,stage,'timings')==v,stage,'timings.'+k+'_value')
  for k in ('prompt_ms','prompt_per_token_ms','prompt_per_second','predicted_ms','predicted_per_token_ms','predicted_per_second'):
   need(k in t and numeric(t[k]) and t[k]>=0,stage,'timings.'+k)
  need('draft_n' not in t and 'draft_n_accepted' not in t,stage,'draft_tokens_absent')
 # Never emit hidden reasoning text; if the model leaks a think tag into visible content,
 # withhold its whole raw text and preserve only digest/count. Grade that case as malformed.
 tag=bool(re.search(r'</?think\b[^>]*>',content,re.I))
 return {'answer': '' if tag else content,'answer_withheld_reasoning_tag':tag,'answer_sha256':hashlib.sha256(content.encode()).hexdigest(),'answer_bytes':len(content.encode()),'finish_reason':reason,'actual_prompt_tokens':p,'actual_completion_tokens':n,'timings_present':timed,'tool_call_proposed':bool(tools),'reasoning_bytes':len(reasoning.encode()),'reasoning_sha256':hashlib.sha256(reasoning.encode()).hexdigest()}
