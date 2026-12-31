"""Fixed precomputed tokenizer vectors, real host CPU; no tokenization or authority."""
from pathlib import Path
import os,json,hashlib,time,sys
import numpy as np
import onnxruntime as ort
M='98a01d88b7de996cdea58c32ca71208c09968d143798814b2ea09d3439dc334f'
V='38ca2353041c551f577f370fb02b410931204c69698823d98c38704ee65e2be2'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 m,v=map(Path,sys.argv[1:]);assert sha(m)==M and sha(v)==V and ort.__version__=='1.22.1'
 vec=json.loads(v.read_text(encoding='utf-8'));opts=ort.SessionOptions();opts.intra_op_num_threads=2;opts.inter_op_num_threads=1;opts.execution_mode=ort.ExecutionMode.ORT_SEQUENTIAL
 start=time.perf_counter();s=ort.InferenceSession(str(m),sess_options=opts,providers=['CPUExecutionProvider']);load=time.perf_counter()-start;assert s.get_providers()==['CPUExecutionProvider'];names={i.name for i in s.get_inputs()};assert {'input_ids','attention_mask'}<=names<={'input_ids','attention_mask','token_type_ids'}
 allvec=[];start=time.perf_counter()
 for batch in vec['batches']:
  assert 1<=len(batch)<=4
  length=len(batch[0]['ids']);assert 1<=length<=128
  x={'input_ids':np.array([r['ids'] for r in batch],dtype=np.int64),'attention_mask':np.array([r['mask'] for r in batch],dtype=np.int64)}
  if 'token_type_ids'in names:x['token_type_ids']=np.array([r['types'] for r in batch],dtype=np.int64)
  y=[a for a in s.run(None,x) if isinstance(a,np.ndarray) and a.shape==(len(batch),length,384)];assert len(y)==1
  mask=x['attention_mask'][:,:,None].astype(np.float32);p=(y[0].astype(np.float32)*mask).sum(1)/np.maximum(mask.sum(1),1);n=np.linalg.norm(p,axis=1,keepdims=True)
  assert np.all(np.isfinite(p)) and np.all(n>0);allvec.extend(p/n)
 elapsed=time.perf_counter()-start;vs=np.asarray(allvec);assert vs.shape==(10,384)
 print(json.dumps({'model_sha':M,'vectors_sha':V,'runtime':ort.__version__,'provider':'CPUExecutionProvider','load_s':load,'infer_s':elapsed,'peak_rss_bytes':int(next(x.split()[1] for x in Path('/proc/self/status').read_text().splitlines() if x.startswith('VmHWM:')))*1024,'embeddings':vs.tolist(),'cosine':(vs@vs.T).tolist(),'execution_authority':False,'truth_verified':False},separators=(',',':'),allow_nan=False))
if __name__=='__main__':main()
