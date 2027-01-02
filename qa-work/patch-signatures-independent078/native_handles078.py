"""QA-only observation of real Windows kernel32 calls. No fake handles or reads."""
import ctypes,os
from pathlib import Path
from unittest.mock import patch
class NativeObserver:
 def __init__(self,root,allowed):
  assert os.name=='nt'
  self.root=root.resolve(strict=True);assert self.root==root
  self.allowed=set(allowed);self.native_loader=ctypes.WinDLL
  self.handles={};self.opens=[];self.final_paths=[];self.reads=[];self.closed=[];self.violations=[]
 def rel(self,path):
  # Native GetFinalPathNameByHandleW uses the Win32 namespace.
  s=str(path)
  if s.startswith('\\\\?\\'):s=s[4:]
  pp=Path(s);assert pp.is_absolute()
  resolved=pp.resolve(strict=True)
  if resolved==self.root:return '.'
  if not resolved.is_relative_to(self.root):
   self.violations.append('foreign_handle_attempt');raise AssertionError('foreign handle')
  rel=resolved.relative_to(self.root).as_posix()
  if rel not in self.allowed and not any(k.startswith(rel+'/') for k in self.allowed):
   self.violations.append('unexpected_handle_attempt');raise AssertionError('unapproved handle')
  return rel
 def enter(self):return patch.object(ctypes,'WinDLL',self.load)
 def load(self,name,*args,**kwargs):
  native=self.native_loader(name,*args,**kwargs)
  if str(name).casefold()!='kernel32':return native
  return Library(native,self)
 def verify_closed(self):
  assert not self.violations and not self.handles and len(self.opens)==len(self.closed)
  assert all(x in self.allowed for x in self.reads)
  assert all(x=='.' or x in self.allowed or any(y.startswith(x+'/') for y in self.allowed) for x in self.final_paths)
 def report(self):
  self.verify_closed();return {'actual_native_opens':self.opens,'actual_final_paths':self.final_paths,'actual_ReadFile_paths':self.reads,'actual_close_count':len(self.closed),'foreign_handle_attempts':len(self.violations)}
class Library:
 def __init__(self,native,observer):self.native=native;self.observer=observer
 def __getattr__(self,name):
  f=getattr(self.native,name)
  if name not in ('CreateFileW','GetFinalPathNameByHandleW','ReadFile','CloseHandle'):return f
  return Function(f,name,self.observer)
class Function:
 def __init__(self,fn,name,o):
  object.__setattr__(self,'fn',fn);object.__setattr__(self,'name',name);object.__setattr__(self,'o',o)
 def __getattr__(self,k):return getattr(self.fn,k)
 def __setattr__(self,k,v):setattr(self.fn,k,v)
 def __call__(self,*args):
  o=self.o;n=self.name
  if n=='CreateFileW':
   rel=o.rel(args[0]);result=self.fn(*args)
   if result not in (None,ctypes.c_void_p(-1).value):
    assert result not in o.handles;o.handles[result]=rel;o.opens.append(rel)
   return result
  handle=args[0];assert handle in o.handles
  if n=='ReadFile':
   rel=o.handles[handle];assert rel in o.allowed
   result=self.fn(*args);o.reads.append(rel)
   return result
  if n=='GetFinalPathNameByHandleW':
   result=self.fn(*args)
   if result and result<args[2]:
    rel=o.rel(args[1].value);assert rel==o.handles[handle];o.final_paths.append(rel)
   return result
  assert n=='CloseHandle'
  result=self.fn(*args);assert result
  o.closed.append(o.handles.pop(handle))
  return result
