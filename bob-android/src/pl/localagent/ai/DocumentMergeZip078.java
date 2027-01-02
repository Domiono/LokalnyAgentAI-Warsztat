package pl.localagent.ai;
import java.io.*;import java.nio.charset.StandardCharsets;import java.util.*;import java.util.zip.*;
/** Exact bounded ZIP subset for the new version only. Never extracts paths. */
final class DocumentMergeZip078{
 static void need(boolean b)throws IOException{if(!b)throw new IOException("Niepotwierdzone archiwum źródeł.");}
 static int u16(byte[] b,int p)throws Exception{need(p>=0&&p<=b.length-2);return (b[p]&255)|((b[p+1]&255)<<8);}
 static long u32(byte[] b,int p)throws Exception{return u16(b,p)|((long)u16(b,p+2)<<16);}
 static int bounded(long n,int max)throws Exception{need(n>=0&&n<=max);return (int)n;}
 static String ascii(byte[] b,int p,int n)throws Exception{need(n>=1&&n<=150&&p>=0&&p<=b.length-n);for(int i=p;i<p+n;i++)need(b[i]>=32&&b[i]<127);return new String(b,p,n,StandardCharsets.US_ASCII);}
 static final class Entry{String name;int off,end,size;long crc;Entry(String name,int off,int end,int size,long crc){this.name=name;this.off=off;this.end=end;this.size=size;this.crc=crc;}}
 static Map<String,byte[]> unzip(byte[] raw,Set<String> names)throws Exception{
  need(raw!=null&&raw.length>=22&&raw.length<=65536&&names.size()<=7);int e=raw.length-22;
  need(u32(raw,e)==0x06054b50L&&u16(raw,e+4)==0&&u16(raw,e+6)==0&&u16(raw,e+8)==names.size()&&u16(raw,e+10)==names.size()&&u16(raw,e+20)==0);
  int cd=bounded(u32(raw,e+16),e),len=bounded(u32(raw,e+12),e);need(cd+len==e);
  int p=cd;Map<String,Entry> expected=new HashMap<>();TreeMap<Integer,Entry> ranges=new TreeMap<>();
  for(int j=0;j<names.size();j++){
   need(p<=e-46&&u32(raw,p)==0x02014b50L);int flags=u16(raw,p+8),method=u16(raw,p+10),nl=u16(raw,p+28),xl=u16(raw,p+30),cl=u16(raw,p+32);
   need((flags&~0x0808)==0&&(method==0||method==8)&&xl==0&&cl==0&&u16(raw,p+34)==0);
   long attrs=u32(raw,p+38);need((attrs&0x10)==0&&((attrs>>>16)&0xf000)!=0xa000);
   long crc=u32(raw,p+16);int csize=bounded(u32(raw,p+20),cd),size=bounded(u32(raw,p+24),30000),off=bounded(u32(raw,p+42),cd);
   need(nl>=1&&p+46+nl<=e);String name=ascii(raw,p+46,nl);need(names.contains(name)&&!expected.containsKey(name)&&off<=cd-30&&u32(raw,off)==0x04034b50L);
   int lnl=u16(raw,off+26),lxl=u16(raw,off+28);need(lnl==nl&&lxl==0&&u16(raw,off+6)==flags&&u16(raw,off+8)==method&&name.equals(ascii(raw,off+30,lnl)));
   int data=off+30+lnl;need(data<=cd&&csize<=cd-data);int end=data+csize;
   if((flags&8)!=0){need(method==8&&u32(raw,off+14)==0&&u32(raw,off+18)==0&&u32(raw,off+22)==0&&end<=cd-16&&u32(raw,end)==0x08074b50L&&u32(raw,end+4)==crc&&u32(raw,end+8)==csize&&u32(raw,end+12)==size);end+=16;}
   else need(u32(raw,off+14)==crc&&u32(raw,off+18)==csize&&u32(raw,off+22)==size);
   Entry x=new Entry(name,off,end,size,crc);need(ranges.put(off,x)==null);expected.put(name,x);p+=46+nl;
  }
  need(p==e&&expected.keySet().equals(names));int last=0;for(Entry x:ranges.values()){need(x.off==last&&x.end>x.off);last=x.end;}need(last==cd);
  Map<String,byte[]> result=new TreeMap<>();try(ZipInputStream zip=new ZipInputStream(new ByteArrayInputStream(raw))){
   ZipEntry ze;while((ze=zip.getNextEntry())!=null){Entry x=expected.get(ze.getName());need(x!=null&&!ze.isDirectory()&&!result.containsKey(x.name));byte[] data=ArtifactPhoto.readBounded(zip,30000);zip.closeEntry();CRC32 crc=new CRC32();crc.update(data);need(data.length==x.size&&crc.getValue()==x.crc);result.put(x.name,data);}
  }need(result.keySet().equals(names));return result;
 }
}
