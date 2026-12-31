"""Generate exact C++ QA fixture using locked HF reference. Separate native host
oracle checks fixed wrapper unchanged; no embedding/model inference."""
import hashlib,json,sys,time
from pathlib import Path
import tokenizers,sentencepiece as spm
from oracle070 import batches_native,hf,TOK,SP,VEC
OLD='4eb2d33356cd743f775ad23fa0d9d1652dcdcd09d9057668de274085544c7477'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 tokfile,spfile,vecfile,oldfile,newfile,outfile=map(Path,sys.argv[1:7]);newsha=sys.argv[7]
 assert [sha(x) for x in (tokfile,spfile,vecfile,oldfile,newfile)]==[TOK,SP,VEC,OLD,newsha]
 assert tokenizers.__version__=='0.21.4' and spm.__version__=='0.2.1'
 start=time.perf_counter();tok=tokenizers.Tokenizer.from_file(str(tokfile));tok.enable_truncation(max_length=128);tok.enable_padding(pad_id=1,pad_token='<pad>');s=spm.SentencePieceProcessor(model_file=str(spfile));load=time.perf_counter()-start
 existing=json.loads(vecfile.read_text())['batches'];old=json.loads(oldfile.read_text());new=json.loads(newfile.read_text());assert len(new)==7 and sum(map(len,new))==20 and all(2<=len(b)<=4 and all(type(t) is str and len(t.encode('utf-8'))<=8192 for t in b) for b in new)
 rows=[];stats={};bad=[];begin=time.perf_counter()
 for kind,batches in [('existing',[[r['text'] for r in b] for b in existing]),('fresh',old),('independent',new)]:
  stats[kind]={'total':0,'exact':0}
  for j,batch in enumerate(batches):
   ref=hf(tok,batch);got=batches_native(s,batch,True)
   if kind=='existing':assert ref==[{k:r[k] for k in ('ids','mask','types')} for r in existing[j]]
   for i,(text,r,c) in enumerate(zip(batch,ref,got)):
    stats[kind]['total']+=1;match=r==c;stats[kind]['exact']+=match
    if not match:bad.append({'id':f'{kind}-{j+1}-{i+1}','reference':r,'candidate':c})
    rows.append('\t'.join([f'{kind}-{j+1}',text.encode('utf-8').hex(),*(','.join(map(str,r[k])) for k in ('ids','mask','types'))]))
 assert len(rows)==58
 outfile.write_text('\n'.join(rows)+'\n',encoding='ascii')
 ms=(time.perf_counter()-begin)*1000;peak=int(next(x.split()[1] for x in Path('/proc/self/status').read_text().splitlines() if x.startswith('VmHWM:')))*1024
 print(json.dumps({'status':'PASS_BOUNDED_HOST_ORACLE' if not bad else 'HOLD_MISMATCH','stats':stats,'failures':bad,'independent_sha':newsha,'tsv_sha':sha(outfile),'tsv_bytes':outfile.stat().st_size,'load_s':load,'compare_ms':ms,'peak_rss_bytes':peak,'model_inference':False,'native_cpp':False,'android':False,'authority':False},indent=2))
if __name__=='__main__':main()
