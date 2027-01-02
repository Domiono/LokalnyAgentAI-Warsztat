"""Local-only reviewed typed plan; no model, router, installation or writer."""
from pathlib import Path
import hashlib,io,zipfile,stat,json,copy,zlib
import collection_graph071 as old
import native_calc069 as calc
from personal_memory import sensitive
from project_read import scrub
H=Path(__file__).resolve().parent/'template'/'computed075'
PINS={'CollectionRules.java':'4fa5ece298049e0ba90106808c2ae2783b9a7999414c044235329a6a8a79b709','CollectionActivity.java':'70a61f56b4f23125573e1e1bd5d4ea3856189e8754ae26aaf627714729a4aa21','CalcRules.java':'f38cc4aab7b262df44dd19e1e167a748c507e99ffc577d5078a0936563009221'}
need=old.need;canonical=old.canonical;sha=old.sha
KIND='computed_collection075';STEM='Bob-Computed-Collection'
NAMES=old.NAMES|{'src/pl/bob/calc/CalcRules.java','plan.json'}
def compile_goal(goal):
 need(old.keys(goal,'platform','network','title','fields','computed','parameters','nodes','outputs') and goal['platform']=='android_records' and goal['network']=='none' and len(canonical(goal))<=8192)
 base=copy.deepcopy(goal);computed=base.pop('computed');fields=old.typed(base['fields'],8);need(type(computed)is list and 1<=len(computed)<=4 and len(fields)+len(computed)<=8)
 runtime=copy.deepcopy(goal);runtime['computed']=[]
 for c in computed:
  need(old.keys(c,'id','label','formula') and old.ident(c['id']) and c['id'] not in fields and type(c['formula']) is str and not sensitive(c['formula']) and scrub(c['formula'])==c['formula']);old.label(c['label'])
  p=calc.parse_formula(c['formula']);need(all(n in fields and fields[n]['type']=='liczba' for n in p['names']))
  f={'id':c['id'],'label':c['label'],'type':'liczba'};fields[c['id']]=f;base['fields'].append(f)
  runtime['computed'].append({'id':c['id'],'label':c['label'],'names':p['names'],'ops':p['ops']})
 old.compile_goal(base);need(len(canonical(runtime))<=8192 and len(canonical(base))<=8192)
 return base,runtime

def preview(goal):
 base,_=compile_goal(goal)
 descriptions=[goal['title'],'Wpisy lokalne: '+', '.join(f['label']+' ('+f['type']+')' for f in goal['fields']), 'Wyliczane zawsze, nie wpisywane i nie zapisywane jako osobne dane:']
 fields={f['id']:f['label'] for f in goal['fields']}
 for c in goal['computed']:
  p=calc.parse_formula(c['formula']);stack=[]
  for k,v in p['ops']:
   if k=='v':stack.append(fields[p['names'][int(v)]])
   elif k=='n':stack.append(v)
   else:b=stack.pop();a=stack.pop();stack.append('('+a+' '+v+' '+b+')')
  descriptions.append(c['label']+' = '+stack[0]);fields[c['id']]=c['label']
 descriptions.append('Do sześciu miejsc po przecinku na każdym kroku. Błędny wynik (np. dzielenie przez zero) blokuje wpis. Bez zmiany istniejących danych.')
 # Reuse actual old graph preview after adapting its field intro to raw/computed distinction.
 descriptions.extend(old.preview(base).splitlines()[3:]);return '\n'.join(descriptions)+'\n'
def package_for(goal):compile_goal(goal);return 'pl.bob.collection.f'+sha(canonical(goal))[:12]
def members(goal):
 base,runtime=compile_goal(goal);o=old.members(base)
 for n,pin in PINS.items():
  b=(H/n).read_bytes();need(sha(b)==pin);o['src/pl/bob/'+('calc/' if n=='CalcRules.java' else 'collection/')+n]=b
 o['AndroidManifest.xml']=o['AndroidManifest.xml'].replace(old.package_for(base).encode(),package_for(goal).encode())
 o['assets/goal.json']=canonical(runtime);o['plan.json']=canonical(goal);o['README.txt']=preview(goal).encode();need(set(o)==NAMES);return o
def source_archive(goal):
 data=members(goal);out=io.BytesIO()
 with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED) as z:
  for n,b in sorted(data.items()):i=zipfile.ZipInfo(n,(1980,1,1,0,0,0));i.compress_type=zipfile.ZIP_DEFLATED;z.writestr(i,b)
 raw=out.getvalue();need(source_goal(raw)==goal);return raw
def source_goal(raw):
 try:
  need(type(raw)is bytes and 22<=len(raw)<=65536 and raw[-22:-18]==b'PK\x05\x06' and raw[-2:]==b'\0\0')
  with zipfile.ZipFile(io.BytesIO(raw)) as z:
   need(set(z.namelist())==NAMES and len(z.namelist())==len(NAMES) and all(not i.is_dir() and not i.flag_bits&1 and i.compress_type==zipfile.ZIP_DEFLATED and not stat.S_ISLNK(i.external_attr>>16) and i.file_size<=30000 for i in z.infolist()))
   goal=json.loads(z.read('plan.json'));expected=members(goal);need(all(z.read(n)==b for n,b in expected.items()));return goal
 except (ValueError,TypeError,KeyError,OSError,zipfile.BadZipFile,zlib.error,RecursionError):return None
