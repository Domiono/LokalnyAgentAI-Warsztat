"""Bounded SVG declaration/active-content metadata, no rendering or network."""
import re,xml.etree.ElementTree as ET
from program_adapters import safe_path
LIMIT=512*1024
NS='http://www.w3.org/2000/svg'
NUM=r'[+-]?(?:[0-9]{1,9}(?:\.[0-9]{1,9})?|\.[0-9]{1,9})(?:[eE][+-]?[0-9]{1,2})?'
def request(text):
 m=re.fullmatch(r'(?iu)(?:sprawdź|sprawdz|przeanalizuj)\s+(?:plik\s+svg|metadane\s+svg)\s+([A-Za-z0-9_./-]{1,160}\.svg)[?!]?',text.strip())
 return m[1] if m else None
def size(s):
 return s if s and re.fullmatch(NUM+r'(?:px|pt|pc|mm|cm|in|em|ex|%)?',s) else 'niepotwierdzony'
def box(s):
 parts=re.split(r'[ ,\t\r\n]+',s.strip()) if s else []
 return ' '.join(parts) if len(parts)==4 and all(re.fullmatch(NUM,x) for x in parts) and float(parts[2])>0 and float(parts[3])>0 else 'niepotwierdzony'
def report(raw):
 if not raw or len(raw)>LIMIT:raise ValueError('limit')
 text=raw.decode('utf-8-sig','strict')
 if '\0' in text or re.search(r'<!DOCTYPE|<!ENTITY',text,re.I):raise ValueError('unsafe declaration')
 # Parse text only; ElementTree neither downloads nor evaluates external resources.
 root=ET.fromstring(text)
 if root.tag!='{'+NS+'}svg':raise ValueError('root')
 count=external=internal=embedded=other=active=events=styles=0
 stack=[(root,0)]
 while stack:
  node,depth=stack.pop();count+=1
  if count>5000 or depth>64:raise ValueError('complexity')
  tag=node.tag.rsplit('}',1)[-1]
  active+=tag in ('script','foreignObject')
  styles+=tag=='style'
  for k,v in node.attrib.items():
   local=k.rsplit('}',1)[-1];value=v.strip()
   events+=local.lower().startswith('on')
   styles+=local=='style'
   if local not in ('href','src'):continue
   if value.startswith('#'):internal+=1
   elif value.lower().startswith('data:'):embedded+=1
   elif value:external+=1
   else:other+=1
  stack.extend((child,depth+1) for child in node)
 return (f"SVG: szerokość {size(root.get('width'))}, wysokość {size(root.get('height'))}; viewBox {box(root.get('viewBox'))}. Elementy {count}.\n"
 f"Odwołania href/src: wewnętrzne {internal}, poza dokumentem {external}, osadzone data {embedded}, puste {other}.\n"
 f"Elementy script/foreignObject {active}; atrybuty on* {events}; style/CSS {styles}.\nTylko metadane XML, bez renderowania, otwierania adresów ani interpretacji CSS. To nie jest ocena bezpieczeństwa SVG.")
def run(ws,path):
 p=safe_path(ws.root,path,{'.svg'})
 with p.open('rb') as f:return report(f.read(LIMIT+1))
