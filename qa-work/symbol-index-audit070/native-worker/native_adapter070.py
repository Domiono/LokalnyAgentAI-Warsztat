"""Experimental subprocess boundary for the exact compiled C syntax worker."""
from dataclasses import dataclass,field
import hashlib,os,pathlib,re,subprocess
from symbol_index070 import Hold
MAX_OUT=4*1024*1024+64
TYPE=re.compile(r'[A-Za-z_][A-Za-z0-9_]{0,99}\Z')
NUM=re.compile(r'(?:0|[1-9][0-9]{0,8})\Z')
@dataclass
class Point: row:int;column:int
@dataclass
class Node:
 type:str;start_byte:int;end_byte:int;start_point:Point;field_name:str
 named_children:list=field(default_factory=list)
 has_error:bool=False
 @property
 def named_child_count(self):return len(self.named_children)
 def named_child(self,n):return self.named_children[n] if 0<=n<len(self.named_children) else None
 def child_by_field_name(self,name):
  return next((n for n in self.named_children if n.field_name==name),None)
@dataclass
class Tree:root_node:Node
def decode(raw,data,lang):
 if len(raw)>MAX_OUT or not raw.endswith(b'\n'):raise Hold('native output cap')
 try:parts=raw.decode('ascii').splitlines()
 except UnicodeError as exc:raise Hold('native protocol') from exc
 if len(parts)<3 or parts[0]!='TS070\t14' or len(parts)>50002:raise Hold('ABI or protocol')
 if parts[-1]!='END\t'+str(len(parts)-2):raise Hold('incomplete native result')
 stack=[];root=None
 expected_root={'cpp':'translation_unit','kotlin':'source_file','gdscript':'source'}[lang]
 begins=[0]
 for i,b in enumerate(data):
  if b==10:begins.append(i+1)
 for line in parts[1:-1]:
  tok=line.split('\t')
  if len(tok)!=7 or not all(NUM.fullmatch(tok[i]) for i in (0,3,4,5,6)):raise Hold('native numeric protocol')
  d,a,b,r,c=(int(tok[i]) for i in (0,3,4,5,6));typ,f=tok[1:3]
  if not TYPE.fullmatch(typ) or f!='-' and not TYPE.fullmatch(f):raise Hold('native identifier protocol')
  if d>128 or d>len(stack) or not 0<=a<=b<=len(data) or r>=len(begins) or begins[r]+c!=a:raise Hold('native range')
  n=Node(typ,a,b,Point(r,c),f)
  stack=stack[:d]
  if d==0:
   if root is not None or typ!=expected_root or f!='-':raise Hold('native root')
   root=n
  else:
   p=stack[-1]
   if not p.start_byte<=a<=b<=p.end_byte:raise Hold('native parent interval')
   if p.named_children and p.named_children[-1].end_byte>a:raise Hold('native sibling interval')
   p.named_children.append(n)
  stack.append(n)
 if root is None:raise Hold('empty native tree')
 return Tree(root)
class NativeParser:
 def __init__(self,worker,sha,lang):
  self.worker=pathlib.Path(worker).resolve(strict=True);self.sha=sha;self.lang=lang
  self.timeout_micros=500000
  if lang not in ('cpp','kotlin','gdscript'):raise Hold('language')
 def parse(self,data):
  if type(data) is not bytes or len(data)>80000:raise Hold('input cap')
  # Validate actual UTF8 before crossing native boundary.
  data.decode('utf-8')
  if hashlib.sha256(self.worker.read_bytes()).hexdigest()!=self.sha:raise Hold('worker digest')
  # No shell or path from source; fixed argv and stdin only. This is a process
  # resource boundary, not a fully sandboxed host security boundary.
  try:
   p=subprocess.run([str(self.worker),self.lang],input=data,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=2,check=False,cwd=self.worker.parent,env={'LANG':'C'})
  except subprocess.TimeoutExpired as exc:raise Hold('native wall deadline') from exc
  if p.returncode!=0:raise Hold('native rejected: '+str(p.returncode))
  return decode(p.stdout,data,self.lang)
def provider(worker,sha):
 def make(languages):
  return {k:NativeParser(worker,sha,k) for k in set(languages)-{'python'}}
 return make
