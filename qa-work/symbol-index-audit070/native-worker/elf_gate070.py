"""Exact ELF64 machine/Android interpreter/16KiB load segment check."""
import pathlib,struct,sys,hashlib
MACHINES={'x86_64':62,'arm64-v8a':183}
def check(data,arch,android=True):
 if len(data)<64 or data[:6]!=b'\x7fELF\x02\x01':raise ValueError('ELF64 little endian')
 typ,machine=struct.unpack_from('<HH',data,16)
 if typ!=3 or machine!=MACHINES[arch]:raise ValueError('PIE arch')
 off=struct.unpack_from('<Q',data,32)[0];size,n=struct.unpack_from('<HH',data,54)
 if size!=56 or not 1<=n<=100 or off+size*n>len(data):raise ValueError('program headers')
 loads=[];interps=[];stack=[]
 for i in range(n):
  t,flags,o,v,_,f,m,a=struct.unpack_from('<IIQQQQQQ',data,off+i*size)
  if o+f>len(data):raise ValueError('file range')
  if t==1:
   if a<16384 or a&(a-1) or o%a!=v%a or f>m or flags&3==3:raise ValueError('load alignment/flags')
   loads.append(a)
  elif t==3:interps.append(data[o:o+f])
  elif t==0x6474e551:stack.append(flags)
 if not loads or len(interps)!=1 or len(stack)!=1 or stack[0]&1:raise ValueError('interpreter or stack')
 if android and interps!=[b'/system/bin/linker64\0']:raise ValueError('not Android shell ELF')
 return {'machine':machine,'loads':loads,'interpreter':interps[0].rstrip(b'\0').decode(),'sha256':hashlib.sha256(data).hexdigest()}
if __name__=='__main__':
 p=pathlib.Path(sys.argv[1]);print(check(p.read_bytes(),sys.argv[2]))
