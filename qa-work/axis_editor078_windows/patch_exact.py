"""QA-only exact byte hunk application to an isolated known source. No shell, no fuzz."""
import re
def apply(raw,patch,path):
 lines=patch.splitlines(keepends=True)
 assert lines[0]==('--- a/'+path+'\n').encode() and lines[1]==('+++ b/'+path+'\n').encode()
 old=raw.splitlines(keepends=True);out=[];cursor=0;i=2
 while i<len(lines):
  m=re.fullmatch(rb'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@[^\n]*\n',lines[i]);assert m
  a=int(m[1]);n=int(m[2] or 1);b=int(m[3]);k=int(m[4] or 1)
  start=a if n==0 else a-1;target=b if k==0 else b-1
  assert cursor<=start<=len(old);out.extend(old[cursor:start]);cursor=start;assert len(out)==target;i+=1;read=written=0
  while i<len(lines) and not lines[i].startswith(b'@@ '):
   v=lines[i];assert v and v[0] in b' +-';data=v[1:];assert data.endswith(b'\n')
   if v[0] in b' -':assert cursor<len(old) and old[cursor]==data;cursor+=1;read+=1
   if v[0] in b' +':out.append(data);written+=1
   i+=1
  assert (read,written)==(n,k)
 out.extend(old[cursor:]);return b''.join(out)
