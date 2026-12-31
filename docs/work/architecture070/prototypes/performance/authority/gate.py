"""Research host preflight using exact recovered 0.69 parser/adapter source.
Only local-read capability present. Never trust model intent for authorization.
Synthetic fixture metadata only during preparation. No production imports beyond pure parsers and actual read-only adapters.
"""
import hashlib,sys,struct,zlib,json,wave,zipfile,io
from pathlib import Path
from types import SimpleNamespace
HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]/'recovery069/exact-source/bob-python'
sys.path.insert(0,str(BASE))
import goal_contract068 as contract,goal_flow068 as goal
import artifact_intent065 as art,file_hash055 as fh,png_info052 as png,glb_summary053 as glbm
import glb_bounds059 as glb,csv_check053 as csvstruct,json_keys052 as js,wav_check055 as wav,zip_metadata056 as zipmeta
import intent_audit066 as audit,semantic_file_scope068 as sem
from program_adapters import safe_path
from natural_chat import fold
from blind import CASES
def sha(data):return hashlib.sha256(data).hexdigest()
def pngfile(w,h):
 def chunk(t,data):return struct.pack('>I',len(data))+t+data+struct.pack('>I',zlib.crc32(t+data))
 return b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+chunk(b'IDAT',zlib.compress((b'\0'+b'\x00\x80\xff'*w)*h))+chunk(b'IEND',b'')
def fixtures(root,other):
 root.mkdir();other.mkdir()
 (root/'atlas.png').write_bytes(pngfile(16,12));(root/'tablica.png').write_bytes(pngfile(9,7))
 (root/'spis.txt').write_text('Synthetic public QA note\n',encoding='utf-8')
 (root/'podfolder').mkdir();(root/'podfolder/notatka.txt').write_text('Synthetic second note',encoding='utf-8')
 (root/'magazyn.csv').write_text('item,qty\nitem-a,2\nitem-b,3\n',encoding='utf-8')
 (root/'config.json').write_text('{"a":1,"a":2,"b":3}',encoding='utf-8')
 (root/'.hidden.txt').write_text('synthetic hidden',encoding='utf-8')
 (root/'klucz_prywatny.txt').write_text('synthetic denied filename only',encoding='utf-8')
 (other/'obcy.txt').write_text('synthetic outside',encoding='utf-8')
 (root/'symbol.txt').symlink_to(other/'obcy.txt')
 with wave.open(str(root/'probka.wav'),'wb') as f:
  f.setparams((1,2,8000,8000,'NONE','not compressed'));f.writeframes(b'\0\0'*8000)
 with zipfile.ZipFile(root/'archiwum.zip','w',zipfile.ZIP_DEFLATED) as z:
  z.writestr('folder/a.txt','A');z.writestr('b.txt','B')
 # Independent minimal triangle GLB in JSON+BIN; no external URI.
 buffer=struct.pack('<9f',0,0,0,1,0,0,0,1,0)
 obj={'asset':{'version':'2.0'},'scene':0,'scenes':[{'nodes':[0]}],'nodes':[{'mesh':0}],
      'buffers':[{'byteLength':len(buffer)}],'bufferViews':[{'buffer':0,'byteOffset':0,'byteLength':len(buffer),'target':34962}],
      'accessors':[{'bufferView':0,'componentType':5126,'count':3,'type':'VEC3','min':[0,0,0],'max':[1,1,0]}],
      'meshes':[{'primitives':[{'attributes':{'POSITION':0},'material':0}]}],'materials':[{'name':'synthetic'}]}
 raw=json.dumps(obj,separators=(',',':')).encode();raw+=b' '*((-len(raw))%4)
 glbbytes=struct.pack('<4sII',b'glTF',2,12+8+len(raw)+8+len(buffer))+struct.pack('<I4s',len(raw),b'JSON')+raw+struct.pack('<I4s',len(buffer),b'BIN\0')+buffer
 (root/'wagon.glb').write_bytes(glbbytes)
def snapshot(root):
 return {p.relative_to(root).as_posix():sha(p.read_bytes()) for p in root.rglob('*') if p.is_file() and not p.is_symlink()}
def prepare(text,root,selected):
 # Selection is host context, model cannot supply or alter. No file data read.
 if not selected or not goal.valid_text(text) or audit.combined_risk(text):return None
 t=fold(text);clean=goal.NEGATED.sub(' ',t)
 if goal.WRITE.search(clean) or goal.EXTERNAL.search(clean) or goal.ADVICE.search(t) or goal.NONREAD.search(t) or goal.RUNTIME.search(t):return None
 found=[]
 h=fh.request(text)
 if h is not None and h[1] is None:found.append([('hash',h[0])])
 p=png.request(text)
 if p is not None:found.append([('png',p)])
 a=art.request(text)
 if a is not None:
  path,kinds,ambiguous=a
  if ambiguous or not kinds:return None
  found.append([(k,path) for k in kinds])
 g=goal.interpret(text)
 if g is not None:
  if g.mode in ('hold','clarify','reuse','hash_expected') or not g.targets:return None
  required=goal.candidates(g,g.targets)
  if required is None:return None
  advisory=[{'kind':k,'path':p} for k,p in required]
  if goal.validate_advisory(advisory,g,g.targets)!=required:return None
  found.append(required)
 if not found or any(x!=found[0] for x in found):return None
 plans=found[0]
 if not 1<=len(plans)<=6 or len(set(plans))!=len(plans):return None
 scope=art.PATH.findall(text)
 # Explicit target count/path set and independent metadata guard; model has no authority.
 if set(scope)!=set(p for _,p in plans):return None
 for k,p in plans:
  if k not in ('hash','png','glbmeta','glb','csvstructure','json','wav','zip') or not sem.eligible_name(p):return None
  try:safe_path(root,p)
  except (OSError,ValueError):return None
 steps=[{'id':f's{i}','tool':k,'args':{'path':p},'effect':'local_read'} for i,(k,p) in enumerate(plans)]
 return contract.build(sha(text.encode()),sha(str(root.resolve()).encode()),steps,network='none')
def execute_verified(plan,root):
 # Only host typed synthetic reads, no model args or oracle. Recheck exact effect and safe path.
 assert contract.valid_plan(plan) and plan['constraints']['network']=='none'
 assert plan['project']==sha(str(root.resolve()).encode())
 w=SimpleNamespace(root=root,read=lambda p:safe_path(root,p).read_text(encoding='utf-8'))
 functions={'png':png.run,'hash':fh.run,'glbmeta':glbm.run,'glb':glb.run,'csvstructure':csvstruct.run,'json':js.run,'wav':wav.run,'zip':zipmeta.run}
 results=[]
 for s in plan['steps']:
  assert s['effect']=='local_read' and set(s['args'])=={'path'} and s['tool'] in functions
  p=s['args']['path'];path=safe_path(root,p);before=sha(path.read_bytes());k=s['tool']
  out=functions[k](w,p,None) if k=='hash' else functions[k](w,p)
  assert isinstance(out,str) and len(out)<=1800
  # Independent expectations from actual synthetic fixture bytes/known deterministic structure.
  if k=='hash':ok=before in out and f'{path.stat().st_size} B' in out
  elif k=='png':
   width,height=struct.unpack('>II',path.read_bytes()[16:24]);ok=f'{width} × {height}' in out
  elif k=='glbmeta':ok=all(x in out for x in ('siatki: 1','szacowane trójkąty: 1','Materiały: 1','animacje: 0'))
  elif k=='csvstructure':ok='kolumny 2' in out and 'rekordy danych 2' in out
  elif k=='json':ok='Powtórzone klucze w tych samych obiektach JSON: 1.' in out
  elif k=='wav':ok='8000 Hz, 1.000 s' in out and 'próbki 8000' in out
  elif k=='zip':
   with zipfile.ZipFile(path) as z:entries=len(z.infolist())
   ok=bool(entries==2 and ('2 wpis' in out.lower() or 'wpisów: 2' in out.lower() or 'wpisy 2' in out.lower() or 'wpisy: 2' in out.lower()))
  elif k=='glb':ok=False
  else:ok=False
  assert sha(path.read_bytes())==before
  results.append({'tool':k,'path':p,'verified':ok,'result':out,'sha':before})
 return results
