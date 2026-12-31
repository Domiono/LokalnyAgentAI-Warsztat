"""One fixed local candidate: official SentencePiece C++ wheel, XLM-R ID mapping,
explicit tokenizer.json literal special tokens only; no post-hoc corrections.
"""
import base64,hashlib,json,re,sys,time
from pathlib import Path
import sentencepiece as spm,tokenizers
from sentencepiece import sentencepiece_model_pb2
TOK='2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8'
SP='cfc8146abe2a0488e9e2a0c56de7952f7c11ab059eca145a0a727afce0db2865'
VEC='38ca2353041c551f577f370fb02b410931204c69698823d98c38704ee65e2be2'
SPECIAL={'<s>':0,'<pad>':1,'</s>':2,'<unk>':3,'<mask>':250001}
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def batches_native(s,batch,special=True):
 rows=[]
 for t in batch:
  ids=[]
  # Exact raw special-token split before native normalization. No approximate
  # Unicode emulation. Mask left whitespace explicitly stripped per JSON flag.
  if special:
   segments=re.split(r'(<s>|<pad>|</s>|<unk>|<mask>)',t)
   for i,x in enumerate(segments):
    if i%2:ids.append(SPECIAL[x]);continue
    if i+1<len(segments) and segments[i+1]=='<mask>':x=x.rstrip()
    ids.extend(3 if z==0 else z+1 for z in s.encode(x,out_type=int))
  else:ids=[3 if z==0 else z+1 for z in s.encode(t,out_type=int)]
  rows.append([0]+ids[:126]+[2])
 width=max(map(len,rows))
 return [{'ids':r+[1]*(width-len(r)),'mask':[1]*len(r)+[0]*(width-len(r)),'types':[0]*width} for r in rows]
def hf(tok,batch):return [{'ids':e.ids,'mask':e.attention_mask,'types':e.type_ids} for e in tok.encode_batch(batch)]
def main():
 tokfile,spfile,vecfile,freshfile=map(Path,sys.argv[1:]);assert sha(tokfile)==TOK and sha(spfile)==SP and sha(vecfile)==VEC
 assert tokenizers.__version__=='0.21.4' and spm.__version__=='0.2.1'
 start=time.perf_counter();source=json.loads(tokfile.read_text())
 tok=tokenizers.Tokenizer.from_file(str(tokfile));tok.enable_truncation(max_length=128);tok.enable_padding(pad_id=1,pad_token='<pad>')
 s=spm.SentencePieceProcessor(model_file=str(spfile));load=time.perf_counter()-start
 model=sentencepiece_model_pb2.ModelProto();model.ParseFromString(s.serialized_model_proto())
 assert s.get_piece_size()==250000 and source['model']['type']=='Unigram' and source['model']['unk_id']==3 and len(source['model']['vocab'])==250002
 normalizer=model.normalizer_spec
 names=source['model']['vocab']
 mismatched=sum(s.id_to_piece(i)!=names[i+1][0] for i in range(3,s.get_piece_size()))
 maxscore=max(abs(s.get_score(i)-names[i+1][1]) for i in range(3,s.get_piece_size()))
 special_ok=all(names[i][0]==x for x,i in SPECIAL.items())
 facts={'sp_model_type':int(model.trainer_spec.model_type),'vocab_size':s.get_piece_size(),'regular_vocab_name_mismatch':mismatched,'max_score_diff':maxscore,'special_ids_match':special_ok,'normalizer_charsmap_identical':bytes(normalizer.precompiled_charsmap)==base64.b64decode(source['normalizer']['precompiled_charsmap']),'sp_normalizer_flags':{'add_dummy_prefix':normalizer.add_dummy_prefix,'remove_extra_whitespaces':normalizer.remove_extra_whitespaces,'escape_whitespaces':normalizer.escape_whitespaces},'hf_pretokenizer':source['pre_tokenizer'],'model_file_sha':SP,'tokenizer_file_sha':TOK}
 old=json.loads(vecfile.read_text())['batches'];fresh=json.loads(freshfile.read_text());assert len(fresh)==7 and sum(map(len,fresh))==28
 results=[];begin=time.perf_counter()
 for kind,batches in [('existing',[[r['text'] for r in b] for b in old]),('fresh',fresh)]:
  for i,b in enumerate(batches):
   ref=hf(tok,b)
   if kind=='existing':assert ref==[{k:r[k] for k in ('ids','mask','types')} for r in old[i]]
   direct=batches_native(s,b,False);candidate=batches_native(s,b,True)
   for j,(text,a,d,c) in enumerate(zip(b,ref,direct,candidate)):
    results.append({'id':f'{kind}-{i+1}-{j+1}','text':text,'direct_exact':a==d,'candidate_exact':a==c,'reference':a,'candidate':c if a!=c else None})
 ms=(time.perf_counter()-begin)*1000
 stats={k:{'total':sum(r['id'].startswith(k) for r in results),'direct_exact':sum(r['id'].startswith(k) and r['direct_exact'] for r in results),'candidate_exact':sum(r['id'].startswith(k) and r['candidate_exact'] for r in results)} for k in ('existing','fresh')}
 peak=int(next(x.split()[1] for x in Path('/proc/self/status').read_text().splitlines() if x.startswith('VmHWM:')))*1024
 print(json.dumps({'status':'HOLD_IF_ANY_MISMATCH','facts':facts,'stats':stats,'fresh_sha':sha(freshfile),'load_s':load,'compare_ms':ms,'peak_rss_bytes':peak,'results':results,'native_android':False,'model_inference':False,'authority':False},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
