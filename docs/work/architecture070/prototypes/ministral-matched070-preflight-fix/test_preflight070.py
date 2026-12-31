"""Pure synthetic response contract test; no server or model invoked."""
import copy
from run_arm import preflight_result,request
ids=[1,2,3]
g='root ::= decision steps missing plan clarify hold chat read compare diagnose propose_fix test_candidate geometry create_copy public_read png_dimensions wav_rate csv_rows json_duplicate_keys'
ok={'generation_settings':{'grammar':g,'grammar_lazy':False,'n_predict':1},'tokens_predicted':1,'tokens_evaluated':3,'stop':True,'truncated':False,'stop_type':'limit','timings':{'cache_n':0,'prompt_n':3,'predicted_n':1}}
assert preflight_result(ok,ids)==(g,1)
zero=copy.deepcopy(ok);zero['tokens_predicted']=0;zero['timings']['predicted_n']=0;zero['stop_type']='eos';assert preflight_result(zero,ids)==(g,0)
def hold(path,value):
 x=copy.deepcopy(ok);y=x
 for k in path[:-1]:y=y[k]
 y[path[-1]]=value
 try:preflight_result(x,ids)
 except (RuntimeError,KeyError,TypeError):return
 raise AssertionError(path)
for p,v in [(('tokens_predicted',),2),(('tokens_predicted',),True),(('generation_settings','n_predict'),0),(('generation_settings','grammar'),''),(('generation_settings','grammar_lazy'),True),(('stop',),False),(('truncated',),True),(('stop_type',),'none'),(('tokens_evaluated',),4),(('timings','cache_n'),1),(('timings','prompt_n'),2),(('timings','predicted_n'),0),(('tool_calls',),[{}])]:hold(p,v)
print('PASS synthetic preflight response: strict one-token cap, native grammar/stop/prompt/cache/decode and no tool accounting; 13 negative cases held, no inference')
