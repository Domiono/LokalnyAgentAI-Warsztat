// Review-only tokenizer parity executable. No network, no weights, no app/JNI.
use std::{env,fs,process,time::Instant};
use sha2::{Sha256,Digest};
use serde_json::{Value,json};
use tokenizers::{Tokenizer,TruncationParams,PaddingParams,PaddingDirection,PaddingStrategy};
const TOK:&str="2c3387be76557bd40970cec13153b3bbf80407865484b209e655e5e4729076b8";
const VEC:&str="38ca2353041c551f577f370fb02b410931204c69698823d98c38704ee65e2be2";
fn read_exact(path:&str,limit:u64,expected:&str)->Result<Vec<u8>,String>{
 let m=fs::metadata(path).map_err(|_|"missing input")?;
 if !m.is_file() || m.len()==0 || m.len()>limit {return Err("input bound".into())}
 let b=fs::read(path).map_err(|_|"read failed")?;
 if format!("{:x}",Sha256::digest(&b))!=expected {return Err("input digest".into())}
 Ok(b)
}
fn run()->Result<Value,String>{
 let a:Vec<String>=env::args().collect();
 if a.len()!=3{return Err("two exact synthetic files only".into())}
 env::set_var("TOKENIZERS_PARALLELISM","false");
 let start=Instant::now();
 let tok_bytes=read_exact(&a[1],32*1024*1024,TOK)?;
 let vec_bytes=read_exact(&a[2],1024*1024,VEC)?;
 let input:Value=serde_json::from_slice(&vec_bytes).map_err(|_|"vector JSON")?;
 if input["tokenizer_sha256"]!=TOK||input["version"]!="0.21.4"{return Err("reference identity".into())}
 let mut tok=Tokenizer::from_bytes(tok_bytes).map_err(|_|"tokenizer decode")?;
 tok.with_truncation(Some(TruncationParams{max_length:128,..Default::default()})).map_err(|_|"truncate setup")?;
 tok.with_padding(Some(PaddingParams{strategy:PaddingStrategy::BatchLongest,direction:PaddingDirection::Right,pad_to_multiple_of:None,pad_id:1,pad_type_id:0,pad_token:"<pad>".into()}));
 let load=start.elapsed().as_millis();let begin=Instant::now();
 let batches=input["batches"].as_array().ok_or("batches")?;
 let mut total=0;let mut max_tokens=0;
 for b in batches{
  let batch=b.as_array().ok_or("batch")?;
  if batch.is_empty()||batch.len()>4{return Err("batch bounds".into())}
  let text:Vec<&str>=batch.iter().map(|r|r["text"].as_str().ok_or("text")).collect::<Result<_,_>>()?;
  if text.iter().any(|t|t.len()>8192){return Err("text bound".into())}
  let enc=tok.encode_batch(text,true).map_err(|_|"encoding failed")?;
  if enc.len()!=batch.len(){return Err("encoded rows".into())}
  for (r,e) in batch.iter().zip(enc){
   if e.get_ids().is_empty()||e.get_ids().len()>128||json!(e.get_ids())!=r["ids"]||json!(e.get_attention_mask())!=r["mask"]||json!(e.get_type_ids())!=r["types"]{return Err(format!("exact token mismatch index {}",total))}
   max_tokens=max_tokens.max(e.get_ids().len());total+=1;
  }
 }
 if total!=10||max_tokens!=128{return Err("fixture completeness".into())}
 let mut peak=0u64;
 if let Ok(s)=fs::read_to_string("/proc/self/status"){for line in s.lines(){if let Some(v)=line.strip_prefix("VmHWM:"){peak=v.split_whitespace().next().unwrap_or("").parse::<u64>().unwrap_or(0)*1024;}}}
 if peak==0||peak>900*1024*1024{return Err("RSS unavailable or budget exceeded".into())}
 Ok(json!({"status":"PASS_TOKENIZER_ONLY","version":"0.21.4","arch":env::consts::ARCH,"os":env::consts::OS,"rows":total,"max_tokens":max_tokens,"ids_masks_types_exact":true,"tokenizer_sha":TOK,"vectors_sha":VEC,"load_ms":load,"encode_ms":begin.elapsed().as_millis(),"peak_rss_bytes":peak,"model_inference":false,"jni":false,"execution_authority":false}))
}
fn main(){match run(){Ok(v)=>println!("{}",v),Err(e)=>{eprintln!("HOLD: {}",e);process::exit(1)}}}
