"""Root-only pretraining split validator. Never loads model. Reports IDs, not text."""
import argparse,collections,difflib,hashlib,itertools,json,pathlib,re,unicodedata
LABELS=tuple('TRWPAGMU');COUNTS={'train':30,'calibration':10,'final':15,'ood':6}
class Hold(ValueError):pass
def must(x,s):
 if not x:raise Hold(s)
def digest(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def strict(p):
 def pairs(x):
  out={}
  for k,v in x:
   must(k not in out,'duplicate JSON field');out[k]=v
  return out
 return json.loads(pathlib.Path(p).read_text(encoding='utf8'),object_pairs_hook=pairs,parse_constant=lambda x:(_ for _ in ()).throw(Hold('nonfinite')))
def norm(s):return ' '.join(re.findall(r'\w+',unicodedata.normalize('NFKC',s).casefold(),re.UNICODE))
def read_blind(path):
 rows=strict(path);must(type(rows) is list and 1<=len(rows)<=300,'blind count');ids=set()
 for r in rows:
  must(type(r) is dict and set(r)=={'id','group_id','context','text','domain'} and all(type(v) is str for v in r.values()),'blind fields')
  must(1<=len(r['id'])<=96 and 1<=len(r['group_id'])<=128 and 1<=len(r['domain'])<=80 and 1<=len(r['text'])<=1000 and len(r['context'])<=1400 and norm(r['text']) and r['id'] not in ids,'blind row bounds')
  ids.add(r['id'])
 return rows
def read_gold(path,rows):
 gold=strict(path);must(type(gold) is list and len(gold)==len(rows),'gold count');out={}
 for r in gold:
  must(type(r) is dict and set(r)=={'id','category'} and type(r['id']) is str and type(r['category']) is str and r['category'] in LABELS and r['id'] not in out,'gold row');out[r['id']]=r['category']
 must(set(out)=={r['id'] for r in rows},'gold IDs');return out
def trigrams(s):return {s[i:i+4] for i in range(len(s)-3)} or {s}
def compare(a,b):
 x,y=norm(a['text']),norm(b['text']);cx,cy=norm(a['context']+' '+a['text']),norm(b['context']+' '+b['text'])
 if x==y or cx==cy:return ('exact',1.0,1.0)
 # Deliberately conservative lexical leak flag; independent semantic review still mandatory.
 ax,by=trigrams(x),trigrams(y);jac=len(ax&by)/len(ax|by)
 if jac<.50:return None
 seq=difflib.SequenceMatcher(None,x,y,autojunk=False).ratio()
 return ('near',round(jac,5),round(seq,5)) if jac>=.82 or seq>=.90 else None
def validate(paths):
 must(set(paths)==set(COUNTS),'four splits required');loaded={};report={};groups={};ids={}
 for name,(bp,gp) in paths.items():
  rows=read_blind(bp);gold=read_gold(gp,rows);counts=collections.Counter(gold.values());expected={'U':48} if name=='ood' else {k:COUNTS[name] for k in LABELS};must(counts==expected,'label balance '+name)
  for x in rows:
   must(x['id'] not in ids,'ID repeated across split');ids[x['id']]=name
   old=groups.get(x['group_id']);must(old is None or old==name,'scenario group leakage');groups[x['group_id']]=name
  loaded[name]=rows;report[name]={'blind_sha256':digest(bp),'gold_sha256':digest(gp),'count':len(rows),'categories':dict(counts),'groups':len({x['group_id'] for x in rows}),'context':sum(bool(x['context']) for x in rows),'domains':dict(collections.Counter(x['domain'] for x in rows))}
 flags=[]
 for (na,aa),(nb,bb) in itertools.combinations(loaded.items(),2):
  for a in aa:
   for b in bb:
    r=compare(a,b)
    if r:flags.append({'split_a':na,'id_a':a['id'],'split_b':nb,'id_b':b['id'],'kind':r[0],'jaccard':r[1],'sequence':r[2]})
 return {'status':'HOLD_LEXICAL_OVERLAP_REVIEW' if flags else 'READY_FOR_INDEPENDENT_SEMANTIC_REVIEW_ONLY','splits':report,'flags':flags,'cross_split_exact':sum(x['kind']=='exact' for x in flags),'semantic_review_required':True,'authority':False,'model_run':False}
if __name__=='__main__':
 p=argparse.ArgumentParser();
 for k in COUNTS:p.add_argument('--'+k,nargs=2,required=True,metavar=('BLIND','GOLD'))
 p.add_argument('--output',required=True);a=p.parse_args();out=validate({k:getattr(a,k) for k in COUNTS});pathlib.Path(a.output).write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n');print(out['status'],len(out['flags']));raise SystemExit(1 if out['flags'] else 0)
