"""Bounded GLB node transform audit; reports declarations, never edits rig/mesh."""
import json,struct,math,re
from program_adapters import safe_path
from project_read import scrub

def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\s+(?:transformacje|skalę i obroty|skale i obroty)\s+(?:węzłów|wezlow)\s+GLB\s+w\s+pliku\s+([A-Za-z0-9_./-]{1,160}\.glb)[?!]?',text.strip());return m[1] if m else None

def vector(v,n):
 if not isinstance(v,list) or len(v)!=n or any(type(x) not in (int,float) or not math.isfinite(x) or abs(x)>1e12 for x in v):raise ValueError('vector')
 return list(map(float,v))
def classify(node):
 if not isinstance(node,dict):return {'invalid'}
 flags=set()
 try:
  if 'matrix' in node:
   m=vector(node['matrix'],16)
   if any(k in node for k in ('translation','rotation','scale')) or any(abs(m[i])>1e-6 for i in (3,7,11)) or abs(m[15]-1)>1e-6:flags.add('invalid')
   axes=[m[i:i+3] for i in (0,4,8)];scale=[math.sqrt(sum(v*v for v in x)) for x in axes]
   if min(scale)>1e-8:
    for i,j in ((0,1),(0,2),(1,2)):
     if abs(sum(x*y for x,y in zip(axes[i],axes[j]))/(scale[i]*scale[j]))>1e-4:flags.add('shear')
    ax,ay,az=axes;det=ax[0]*(ay[1]*az[2]-ay[2]*az[1])-ax[1]*(ay[0]*az[2]-ay[2]*az[0])+ax[2]*(ay[0]*az[1]-ay[1]*az[0])
    if det<0:flags.add('mirror')
  else:
   vector(node.get('translation',[0,0,0]),3);q=vector(node.get('rotation',[0,0,0,1]),4);s=vector(node.get('scale',[1,1,1]),3);scale=list(map(abs,s))
   if abs(sum(v*v for v in q)-1)>1e-4:flags.add('quaternion')
   if any(v<0 for v in s):flags.add('mirror')
  if min(scale)<=1e-8:flags.add('zero')
  if max(scale)-min(scale)>1e-4*max(1,max(scale)):flags.add('nonuniform')
 except (ValueError,TypeError,OverflowError):flags.add('invalid')
 return flags
LABEL={'invalid':'nieprawidłowy zapis','zero':'zerowa skala','mirror':'ujemna skala lub odbicie','nonuniform':'niejednorodna skala','quaternion':'quaternion poza normą','shear':'nieortogonalna macierz'}
def inspect(read,size):
 if not 20<=size<=2**31:raise ValueError('size')
 magic,version,declared=struct.unpack('<4sII',read(0,12));n,kind=struct.unpack('<I4s',read(12,8));
 if magic!=b'glTF' or version!=2 or declared!=size or kind!=b'JSON' or n>2_000_000 or n%4 or 20+n>size:raise ValueError('header')
 doc=json.loads(read(20,n).decode('utf-8','strict'));nodes=doc.get('nodes',[])
 if not isinstance(nodes,list):raise ValueError('nodes')
 counts={k:0 for k in LABEL};rows=[]
 for i,node in enumerate(nodes[:2000]):
  flags=classify(node)
  for k in flags:counts[k]+=1
  if flags and len(rows)<12:
   name=node.get('name') if isinstance(node,dict) else None;name=scrub(re.sub(r'[\x00-\x1f]',' ',name))[:80] if isinstance(name,str) and name else f'Węzeł {i}'
   rows.append(f'{i}. {name}: '+', '.join(LABEL[k] for k in LABEL if k in flags))
 out=[f'GLB: węzły sprawdzone {min(len(nodes),2000)} z {len(nodes)}. '+', '.join(f'{LABEL[k]} {counts[k]}' for k in LABEL)+'.',*rows]
 if len(nodes)>2000 or len(rows)>=12:out.append('Lista ograniczona.')
 out.append('Tylko jawne lokalne transformacje w JSON glTF. Ujemna/niejednorodna skala może być zamierzona; nie dowodzi deformacji ani błędu szkieletu. Nie zmieniam i nie renderuję modelu.')
 return '\n'.join(out)
def run(w,path):
 p=safe_path(w.root,path,{'.glb'})
 with p.open('rb') as f:
  f.seek(0,2);size=f.tell()
  def read(off,n):
   f.seek(off);data=f.read(n)
   if len(data)!=n:raise ValueError('read')
   return data
  return inspect(read,size)
