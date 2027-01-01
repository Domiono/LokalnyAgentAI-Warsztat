"""Pinned local ONNX encoder. Import runtime only on explicit reviewed run."""
import pathlib,hashlib,time
import numpy as np
from split_lock import must
from study_core import DIM, matrix,format_text
GRAPH_BYTES=118412398;GRAPH_SHA='783fea82d71a58179b830a4dbd2d58447e640609e98eedf9ffa12622d375a672'
TOKENIZER_BYTES=9081518;TOKENIZER_SHA='2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8'
MAX_TOKENS=128
def pin(p,n,h):
 p=pathlib.Path(p);must(p.is_file() and not p.is_symlink() and p.stat().st_size==n,'asset size/path');q=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024**2),b''):q.update(b)
 must(q.hexdigest()==h,'asset SHA');return str(p.resolve())
class Encoder:
 def __init__(self,graph,tokenizer):
  # No trust_remote_code, remote model loader, torch or automatic fetch.
  import onnxruntime as ort
  from tokenizers import Tokenizer
  start=time.monotonic();g=pin(graph,GRAPH_BYTES,GRAPH_SHA);t=pin(tokenizer,TOKENIZER_BYTES,TOKENIZER_SHA)
  opts=ort.SessionOptions();opts.intra_op_num_threads=4;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL;opts.graph_optimization_level=ort.GraphOptimizationLevel.ORT_ENABLE_BASIC
  self.s=ort.InferenceSession(g,sess_options=opts,providers=['CPUExecutionProvider']);self.s.disable_fallback();must(self.s.get_providers()==['CPUExecutionProvider'],'unexpected provider')
  inputs=self.s.get_inputs();self.names={x.name for x in inputs};must(self.names in ({'input_ids','attention_mask'},{'input_ids','attention_mask','token_type_ids'}) and all(x.type=='tensor(int64)' for x in inputs),'unsupported graph input contract')
  out=self.s.get_outputs();must(any(x.name=='last_hidden_state' and x.type=='tensor(float)' for x in out),'unsupported graph output contract')
  self.t=Tokenizer.from_file(t);self.t.no_truncation();self.t.no_padding();self.load_ms=(time.monotonic()-start)*1000
  self.runtime_version=ort.__version__
 def encode(self,row):
  start=time.monotonic();enc=self.t.encode(format_text(row),add_special_tokens=True);ids=enc.ids;mask=enc.attention_mask;types=enc.type_ids;n=len(ids)
  if n>MAX_TOKENS:return None,{'id':row['id'],'status':'hold_token_cap','tokens':n,'wall_ms':(time.monotonic()-start)*1000}
  must(1<=n<=MAX_TOKENS and len(mask)==len(types)==n and all(type(x) is int and 0<=x<250037 for x in ids) and all(x in (0,1) for x in mask) and any(mask) and all(x in (0,1) for x in types),'token contract')
  payload={'input_ids':np.array([ids],dtype=np.int64),'attention_mask':np.array([mask],dtype=np.int64)}
  if 'token_type_ids' in self.names:payload['token_type_ids']=np.array([types],dtype=np.int64)
  out=self.s.run(['last_hidden_state'],payload);must(len(out)==1,'encoder result');v=np.asarray(out[0]);must(v.shape==(1,n,DIM) and np.isfinite(v).all(),'encoder tensor shape/nonfinite')
  emb=(v[0]*np.asarray(mask,dtype=np.float32)[:,None]).sum(0)/sum(mask);emb=matrix([emb])[0]
  return emb,{'id':row['id'],'status':'encoded','tokens':n,'wall_ms':(time.monotonic()-start)*1000}
