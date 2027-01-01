import copy,json
from verify_model_probe import verify
def row(mode,exitval,i):
 gen=str(i)*32;o=[100,2,1000,10209,90000];w=[100+i*2,100,1000+i*2,10209,3000];c=[101+i*2,w[0],1001+i*2,10209,3000]
 return {'generation':gen,'mode':mode,'phase':'reaped','owner':o,'wrapper':w,'child':c,'wrapper_exit':exitval,'receipt':f'SPAWN gen={gen} mode={mode} parent=100 self={w[0]} child={c[0]}\nGO gen={gen} child={c[0]}\nREAPED gen={gen} child={c[0]} phase=0 exit={exitval} signal=0\n','engine_log':'version: 1.2.0-dev (build 1, commit 7b923e6)\nbuilt with Clang 19.0.1 for Android x86_64\n' if mode=='version' else "invalid magic characters: 'NOPE', expected 'GGUF'\nexiting due to model loading error",'native_waitpid':True,'wrapper_gone':True,'child_gone':True,'owner_alive':True,'elapsed_ms':400,'fixture_bytes':0 if mode=='version' else 4}
d={'initial_available_kb':2000000,'minimum_sampled_available_kb':1800000,'sampled_peak_kb':120000,'cases':[row('version',0,1),row('invalid',1,2)]}
def data(x):return 'INSTRUMENTATION_RESULT: result=PINNED_NO_MODEL_OWNER_PASS\nINSTRUMENTATION_RESULT: diagnostic='+json.dumps(x)+'\nINSTRUMENTATION_CODE: -1\n'
assert verify(data(d))['status'].startswith('PASS');n=0
for k,v in [('phase','running'),('wrapper_exit',0),('native_waitpid',False),('child_gone',False),('owner_alive',False),('fixture_bytes',0),('receipt',d['cases'][1]['receipt'].replace('GO gen=','NO gen=')),('generation',d['cases'][0]['generation']),('engine_log','exiting due to HTTP server error'),('engine_log','CANNOT LINK EXECUTABLE'),('engine_log','synthetic invalid')]:
 x=copy.deepcopy(d);x['cases'][1][k]=v
 try:verify(data(x))
 except AssertionError:n+=1
 else:raise AssertionError(k)
for k,v in [('sampled_peak_kb',393217),('minimum_sampled_available_kb',524287),('initial_available_kb',1048575)]:
 x=copy.deepcopy(d);x[k]=v
 try:verify(data(x))
 except AssertionError:n+=1
 else:raise AssertionError(k)
# Exact anchored version diagnostic is separate from unchanged invalid-loader gate.
for log in [d['cases'][0]['engine_log'].replace('7b923e6','7b923e60a'),
            d['cases'][0]['engine_log'].replace('7b923e6','7b923e7'),
            d['cases'][0]['engine_log'].replace('x86_64','arm64-v8a'),
            d['cases'][0]['engine_log'].replace('1.2.0-dev','1.2.1-dev'),
            d['cases'][0]['engine_log'].replace('19.0.1','19.0.2'),
            'untrusted preamble\n'+d['cases'][0]['engine_log'],
            d['cases'][0]['engine_log']+'synthetic\n',
            d['cases'][0]['engine_log'].replace('build 1','build 2')]:
 x=copy.deepcopy(d);x['cases'][0]['engine_log']=log
 try:verify(data(x))
 except AssertionError:n+=1
 else:raise AssertionError('wrong version diagnostic accepted')
print(f'PASS synthetic parser positive and {n} negative exact proof cases (not native evidence)')
