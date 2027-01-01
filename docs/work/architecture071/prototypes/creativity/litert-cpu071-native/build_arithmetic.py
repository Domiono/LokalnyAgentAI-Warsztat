#!/usr/bin/env python3
"""Deterministic minimal TFLite ADD FlatBuffer from schema; no trained weights or external dependencies."""
import argparse,hashlib,struct,pathlib
class Writer:
    def __init__(self):self.data=bytearray(b'\0\0\0\0TFL3')
    def align(self,n):self.data.extend(b'\0'*((-len(self.data))%n))
    def append(self,fmt,*v):p=len(self.data);self.data+=struct.pack('<'+fmt,*v);return p
    def set(self,p,fmt,*v):struct.pack_into('<'+fmt,self.data,p,*v)
    def table(self,n,present):
        self.align(2);v=self.append('HH',4+2*n,4+4*n)
        for i in range(n):self.append('H',4+4*i if i in present else 0)
        self.align(4);t=self.append('i',len(self.data)-v);self.data.extend(b'\0'*(4*n));return t
    def slot(self,t,i):return t+4+4*i
    def field(self,t,i,fmt,v):self.set(self.slot(t,i),fmt,v)
    def ref(self,p,target):assert target>p;self.set(p,'I',target-p)
    def link(self,t,i,target):self.ref(self.slot(t,i),target)
    def ints(self,a):
        self.align(4);p=self.append('I',len(a))
        for v in a:self.append('i',v)
        return p
    def list_refs(self,n):
        self.align(4);p=self.append('I',n)
        self.data.extend(b'\0'*(4*n));return p,[p+4+4*i for i in range(n)]
    def string(self,s):
        self.align(4);p=self.append('I',len(s));self.data.extend(s.encode('ascii')+b'\0');return p

def make():
    w=Writer();root=w.table(5,{0,1,2,3,4});w.set(0,'I',root);w.field(root,0,'I',3)
    opcodes,refs=w.list_refs(1);w.link(root,1,opcodes)
    code=w.table(4,{0,2,3});w.ref(refs[0],code);w.field(code,0,'B',0);w.field(code,2,'i',1);w.field(code,3,'i',0)
    graphs,refs=w.list_refs(1);w.link(root,2,graphs);g=w.table(5,{0,1,2,3,4});w.ref(refs[0],g)
    ts,refs=w.list_refs(3);w.link(g,0,ts)
    for i,name in enumerate(('left','right','sum')):
        t=w.table(4,{0,1,2,3});w.ref(refs[i],t);w.link(t,0,w.ints([1,4]));w.field(t,1,'b',0);w.field(t,2,'I',0);w.link(t,3,w.string(name))
    w.link(g,1,w.ints([0,1]));w.link(g,2,w.ints([2]));ops,refs=w.list_refs(1);w.link(g,3,ops)
    op=w.table(5,{0,1,2,3,4});w.ref(refs[0],op);w.field(op,0,'I',0);w.link(op,1,w.ints([0,1]));w.link(op,2,w.ints([2]));w.field(op,3,'B',11)
    opt=w.table(1,{0});w.field(opt,0,'b',0);w.link(op,4,opt)
    w.link(g,4,w.string('main'));w.link(root,3,w.string('Bob synthetic ADD; no weights'))
    bs,refs=w.list_refs(1);w.link(root,4,bs);empty=w.table(0,set());w.ref(refs[0],empty)
    return bytes(w.data)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('output',type=pathlib.Path);args=a.parse_args();d=make();args.output.write_bytes(d);print(len(d),hashlib.sha256(d).hexdigest())
