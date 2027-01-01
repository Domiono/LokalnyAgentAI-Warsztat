#!/usr/bin/env python3
"""Independent bounded reader for this tiny no-weight graph subset, not a generic FlatBuffer validator."""
import pathlib,struct,hashlib,sys,math,json
class Invalid(ValueError):pass
class Reader:
 def __init__(self,data):
  self.b=data
  if not 16<=len(data)<=4096 or data[4:8]!=b'TFL3':raise Invalid('header/size')
 def get(self,p,fmt):
  n=struct.calcsize('<'+fmt)
  if p<0 or p+n>len(self.b):raise Invalid('bounds')
  return struct.unpack_from('<'+fmt,self.b,p)[0]
 def target(self,p):
  d=self.get(p,'I');q=p+d
  if not d or q<=p or q>=len(self.b) or q%4:raise Invalid('offset')
  return q
 def tab(self,p,fields):
  if p%4:raise Invalid('table align')
  v=p-self.get(p,'i');sz=self.get(v,'H');obj=self.get(v+2,'H')
  if v<8 or v%2 or sz!=4+2*fields or obj<4 or v+sz>p or p+obj>len(self.b):raise Invalid('table')
  offsets=[self.get(v+4+2*i,'H') for i in range(fields)]
  present=[x for x in offsets if x]
  if len(set(present))!=len(present) or any(x<4 or x+4>obj or x%4 for x in present):raise Invalid('field')
  return [p+x if x else None for x in offsets]
 def required(self,p):
  if p is None:raise Invalid('absent field')
  return p
 def read(self,t,i,fmt,default=0):return self.get(t[i],fmt) if t[i] is not None else default
 def vec(self,p,n,refs=False):
  p=self.target(self.required(p));count=self.get(p,'I')
  if count!=n or p+4+4*n>len(self.b):raise Invalid('vector')
  return [self.target(p+4+i*4) if refs else self.get(p+4+i*4,'i') for i in range(n)]
 def str(self,p,expected):
  p=self.target(self.required(p));n=self.get(p,'I');d=expected.encode('ascii')
  if n!=len(d) or p+4+n>=len(self.b) or self.b[p+4:p+5+n]!=d+b'\0':raise Invalid('string')
def require(c):
 if not c:raise Invalid('schema constraint')
def verify(data):
 r=Reader(data);root=r.tab(r.target(0),5);require(r.read(root,0,'I')==3)
 code=r.tab(r.vec(root[1],1,True)[0],4);require(r.read(code,0,'b')==0 and code[1] is None and r.read(code,2,'i',1)==1 and r.read(code,3,'i')==0)
 graph=r.tab(r.vec(root[2],1,True)[0],5);roots=r.vec(graph[0],3,True)
 for p,name in zip(roots,['left','right','sum']):
  t=r.tab(p,4);require(r.vec(t[0],2)==[1,4] and r.read(t,1,'b')==0 and r.read(t,2,'I')==0);r.str(t[3],name)
 require(r.vec(graph[1],2)==[0,1] and r.vec(graph[2],1)==[2]);op=r.tab(r.vec(graph[3],1,True)[0],5);require(r.read(op,0,'I')==0 and r.vec(op[1],2)==[0,1] and r.vec(op[2],1)==[2] and r.read(op,3,'B')==11)
 opt=r.tab(r.target(r.required(op[4])),1);require(r.read(opt,0,'b')==0);r.str(graph[4],'main');r.str(root[3],'Bob synthetic ADD; no weights');require(r.tab(r.vec(root[4],1,True)[0],0)==[])
 # Model has one ADD, no constant/weight buffers, FLOAT32 [1,4] inputs/output, no activation.
 return {'schema_version':3,'op':'ADD','shape':[1,4],'dtype':'FLOAT32','weight_buffers':0,'input_count':2,'output_count':1,'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
CASES=[([1.5,-2,3.25,0],[2.5,4,-1.25,8],[4,2,2,8]),([-4,0.5,7,-0.25],[1,-1.5,-3,0.25],[-3,-1,4,0])]
def reference():
 for left,right,expected in CASES:
  require([a+b for a,b in zip(left,right)]==expected)
 return [{'left':l,'right':r,'expected':e} for l,r,e in CASES]
if __name__=='__main__':print(json.dumps({'fixture':verify(pathlib.Path(sys.argv[1]).read_bytes()),'reference':reference()},indent=2))
