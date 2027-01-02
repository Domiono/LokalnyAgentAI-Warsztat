"""Exact reviewed package scope/bytes; no downloads or execution here."""
import hashlib,json,re,stat,zipfile
from pathlib import Path,PurePosixPath
import binding078 as B
DOCS=frozenset(('START.cmd','README.md','PRZECZYTAJ-NAJPIERW.txt','PRZECZYTAJ.txt'))
STAMP=(1980,1,1,0,0,0)
def need(x,msg):
 if not x:raise ValueError(msg)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(f):
 h=hashlib.sha256();n=0
 for b in iter(lambda:f.read(1024*1024),b''):h.update(b);n+=len(b)
 return n,h.hexdigest()
def file_digest(p):
 need(p.is_file() and not p.is_symlink() and all(not x.is_symlink() for x in p.parents),'regular input required')
 with p.open('rb') as f:return digest(f)
def hexid(v,n=64):return type(v)is str and re.fullmatch('[a-f0-9]{'+str(n)+'}',v) is not None
def source_bound():
 need(hexid(B.HEAD,40) and hexid(B.TREE,40) and hexid(B.MAP) and hexid(B.SELECTION_SHA) and type(B.SOURCE_COUNT)is int and B.SOURCE_COUNT>0,'HOLD: final source and selection binding not reviewed')
def plan_bound():source_bound();need(hexid(B.PLAN),'HOLD: exact member plan not reviewed')
def delivery_bound():
 plan_bound();need(hexid(B.EXACT_RELEASE_ZIP) and hexid(B.EXACT_RELEASE_PROOF) and hexid(B.EXACT_RECONSTRUCTED_PROOF),'HOLD: exact delivered package/proof/member-equivalent binding not reviewed')
def safe_rel(n):
 return isinstance(n,str) and 0<len(n)<=250 and '\\' not in n and not n.startswith('/') and not any(ord(c)<32 or c in ':<>"|?*' for c in n) and all(t and t not in ('.','..') and not t.endswith((' ','.')) and not re.fullmatch(r'(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(?:\..*)?',t) for t in n.split('/'))
def safe(n):return safe_rel(n) and n.startswith(B.PREFIX) and len(n)>len(B.PREFIX)
def unique(pairs):
 d={}
 for k,v in pairs:
  need(k not in d,'duplicate JSON field');d[k]=v
 return d
def load_json(p,h):
 need(p.is_file() and not p.is_symlink() and p.stat().st_size<=8*1024**2,'bounded regular JSON')
 raw=p.read_bytes();need(hexid(h) and sha(raw)==h,'exact JSON digest: '+p.name);return json.loads(raw,object_pairs_hook=unique)
def canonical(m):return (json.dumps(m,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode()
def source_map(source,p):
 source_bound();m=load_json(p,B.MAP);need(type(m)is dict and len(m)==B.SOURCE_COUNT and len(m)==len({n.casefold() for n in m}) and canonical(m)==p.read_bytes(),'exact canonical source inventory')
 for n,h in m.items():
  need(safe_rel(n) and hexid(h) and file_digest(source/n)[1]==h,'final source blob mismatch: '+n)
 return m
def source_name(p):
 if not safe_rel(p) or not p.startswith('bob-python/'):return False
 n=p[len('bob-python/'):]
 return ('/' not in n and (n.endswith('.py') or n.endswith('.jinja'))) or (n.startswith('template/') and n.count('/')==1 and n.endswith('.java')) or n in ('geometry/verify.py','geometry/geometry.mjs','template/computed075/CalcRules.java','template/computed075/CollectionActivity.java','template/computed075/CollectionRules.java')
def top(m):return {p for p in m if source_name(p) and len(p.split('/'))==2}
def verify_prior(old_plan_path,old_proof_path):
 plan=load_json(old_plan_path,B.PREVIOUS_PLAN_SHA);proof=load_json(old_proof_path,B.PREVIOUS_PROOF_SHA)
 need((proof['head'],proof['tree'],proof['source_manifest_sha256'],proof['package_sha256'],proof['package_bytes'])==(B.PREVIOUS_HEAD,B.PREVIOUS_TREE,B.PREVIOUS_MAP,B.PREVIOUS_ZIP_SHA,B.PREVIOUS_ZIP_BYTES),'previous actual release identity')
 need(proof['status']=='PASS_EXACT_WINDOWS_PORTABLE_ZIP','previous actual package proof')
 rows=plan['entries'];values=proof['members'];need(set(rows)==set(values) and len(rows)==len({n.casefold() for n in rows})==plan['entry_count']==proof['entry_count'],'previous member inventory')
 for n,r in rows.items():
  v=values[n];need(safe_rel(n) and n.startswith(B.PREVIOUS_PREFIX) and r['bytes']==v['bytes'] and r['sha256']==v['sha256'] and re.fullmatch('[a-f0-9]{8}',v['CRC32']),'previous member proof')
 return plan,proof
def selection(m,selection_path,prior):
 s=load_json(selection_path,B.SELECTION_SHA)
 need(s['status']=='FINAL_REVIEWED_SOURCE_SELECTION_078','HOLD: final names not reviewed')
 old={r['origin']['member'] for r in prior['entries'].values() if r['origin']['input']=='final_source'}
 def sorted_unique(v):return type(v)is list and v==sorted(set(v)) and all(type(x)is str for x in v)
 for k in ('prior_source_names','prior_top_nonselected','runtime_sources','explicit_new_runtime'):need(sorted_unique(s[k]),'canonical reviewed names')
 need(set(s['prior_source_names'])==old,'prior selected inventory')
 omitted=set(s['prior_top_nonselected']);extra=set(s['explicit_new_runtime']);excluded=set(s['explicit_new_nonruntime']);removed=set(s['explicit_removed_prior_runtime'])
 names=set(s['runtime_sources'])
 need(omitted.isdisjoint(old) and all(source_name(p) and len(p.split('/'))==2 for p in omitted),'old excluded top-level QA inventory')
 need(extra.isdisjoint(old|omitted|excluded) and removed<=old and names==(old-removed)|extra and all(source_name(p) and p in m for p in names),'explicit runtime source selection')
 need(all(type(v)is str and 0<len(v)<=400 for k in ('explicit_removed_prior_runtime','explicit_new_nonruntime') for v in s[k].values()),'reviewed exclusions/removals reasons')
 need(all(p not in m for p in removed),'removed previous runtime still in source; review explicitly')
 old_top={p for p in old if len(p.split('/'))==2}|omitted
 need(top(m)-old_top=={p for p in extra if len(p.split('/'))==2}|excluded and excluded<=top(m) and excluded.isdisjoint(names),'HOLD: new top-level sources must be explicitly classified')
 return names
def validate_plan(plan,require_bound=True):
 if require_bound:plan_bound()
 else:source_bound()
 need((plan['head'],plan['tree'],plan['source_manifest_sha256'],plan['source_map_count'],plan['source_selection_sha256'])==(B.HEAD,B.TREE,B.MAP,B.SOURCE_COUNT,B.SELECTION_SHA),'plan exact source')
 need(plan['status']=='REVIEWED_WINDOWS_PORTABLE_MEMBER_PLAN_078' and plan.get('previous_exact_package_sha256')==B.PREVIOUS_ZIP_SHA,'plan status and prior runtime origin')
 rows=plan['entries'];need(type(rows)is dict and rows and len(rows)==len({n.casefold() for n in rows})==plan['entry_count'],'member count/scope')
 need(0<sum(r['bytes'] for r in rows.values())==plan['uncompressed_bytes']<=512*1024**2,'member total')
 categories={'final_source':0,'exact_released_077_zip':0,'reviewed_generated_literal':0}
 generated=set()
 for n,row in rows.items():
  need(safe(n) and set(row)=={'bytes','sha256','origin'} and type(row['bytes'])is int and 0<row['bytes']<=200*1024**2 and hexid(row['sha256']),'member row')
  rel=n[len(B.PREFIX):];o=row['origin'];kind=o['input'];need(kind in categories,'known origin');categories[kind]+=1
  if kind=='final_source':need(o=={'input':kind,'member':'bob-python/'+rel} and source_name(o['member']),'reviewed source origin')
  elif kind=='exact_released_077_zip':
   need(o=={'input':kind,'member':B.PREVIOUS_PREFIX+rel} and (rel.startswith(('llama/','sd/','python/','models/')) and rel.count('/')==1 or rel in ('geometry/node-runtime/LICENSE','geometry/node-runtime/node.exe','geometry/package/LICENSE','geometry/package/manifold.js','geometry/package/manifold.wasm','geometry/package/package.json')),'reviewed retained runtime origin')
  else:
   need(set(o)=={'input','utf8_text'} and rel in DOCS and type(o['utf8_text'])is str,'reviewed literal scope')
   b=o['utf8_text'].encode();need((len(b),sha(b))==(row['bytes'],row['sha256']),'generated exact bytes');generated.add(rel)
 need(generated==DOCS and categories==plan['category_counts'],'exact category inventory')
 return rows
def archive_rows(path,rows):
 with zipfile.ZipFile(path) as z:
  names=z.namelist();need(names==sorted(rows) and len(names)==len(set(names))==len({n.casefold() for n in names}) and not z.comment,'exact package order/scope')
  proof={}
  for i in z.infolist():
   n=i.filename;r=rows[n];need(safe(n) and not i.is_dir() and not stat.S_ISLNK(i.external_attr>>16) and not i.flag_bits&1 and i.file_size==r['bytes'] and i.date_time==STAMP and i.compress_type==zipfile.ZIP_DEFLATED and i.create_system==0 and i.external_attr==32 and not i.extra and not i.comment,'ZIP member metadata')
   with z.open(i) as f:actual=digest(f)
   need(actual==(r['bytes'],r['sha256']),'ZIP member exact SHA/CRC')
   proof[n]={'bytes':actual[0],'sha256':actual[1],'CRC32':f'{i.CRC:08x}'}
  need(z.testzip() is None,'full CRC');return proof
def proof_for(path,rows,*,ephemeral=False):
 members=archive_rows(path,rows);size,h=file_digest(path)
 p={'status':'PASS_EXACT_WINDOWS_PORTABLE_ZIP','head':B.HEAD,'tree':B.TREE,'source_manifest_sha256':B.MAP,'plan_sha256':B.PLAN,'entry_count':len(members),'total_uncompressed_bytes':sum(x['bytes'] for x in members.values()),'package_bytes':size,'package_sha256':h,'members':members}
 if ephemeral:p['ephemeral_member_equivalent_only']=True
 return p
def proof_bytes(p):return (json.dumps(p,sort_keys=True,separators=(',',':'))+'\n').encode()
