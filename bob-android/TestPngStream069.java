package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.zip.*;
import java.nio.*;
import java.nio.charset.*;
import java.nio.file.Files;
import android.os.Debug;
/** Actual Android strict PNG decoder old/new allocation and byte parity. */
public final class TestPngStream069 {
 static void yes(boolean value,String what){if(!value)throw new AssertionError(what);}
 static long allocated(){return Long.parseLong(Debug.getRuntimeStat("art.gc.bytes-allocated"));}
 static long median(long[] values){Arrays.sort(values);return values[values.length/2];}
 static PngAlpha056.Decoded oldDecode(byte[] raw)throws Exception{
  if(raw.length<33||raw.length>8*1024*1024)throw new IOException("limit");long[] d=PngInfo052.dimensions(Arrays.copyOf(raw,33));int w=(int)d[0],h=(int)d[1],color=(int)d[3],ch=color==0?1:color==2?3:color==4?2:color==6?4:0;
  if(ch==0||d[2]!=8||raw[28]!=0||(long)w*h>1024*1024)throw new IOException("unsupported");
  ByteArrayOutputStream blocks=new ByteArrayOutputStream();int pos=8;boolean idat=false,closed=false,ended=false;
  while(pos+12<=raw.length){
   long nLong=Integer.toUnsignedLong(ByteBuffer.wrap(raw,pos,4).getInt()),endLong=(long)pos+12+nLong;if(endLong>raw.length)throw new IOException("truncated");int n=(int)nLong,end=(int)endLong;
   String kind=new String(raw,pos+4,4,java.nio.charset.StandardCharsets.US_ASCII);CRC32 crc=new CRC32();crc.update(raw,pos+4,4+n);if(crc.getValue()!=Integer.toUnsignedLong(ByteBuffer.wrap(raw,end-4,4).getInt()))throw new IOException("crc");
   if(Arrays.asList("tRNS","acTL","fcTL","fdAT").contains(kind))throw new IOException("unsupported");
   if(kind.equals("IHDR")){if(pos!=8||n!=13)throw new IOException("header");}
   else if(kind.equals("IDAT")){if(closed)throw new IOException("IDAT");idat=true;blocks.write(raw,pos+8,n);}
   else if(kind.equals("IEND")){if(n!=0)throw new IOException("IEND");ended=true;pos=end;break;}
   else if(Character.isUpperCase(kind.charAt(0))&&!kind.equals("PLTE"))throw new IOException("critical");
   if(idat&&!kind.equals("IDAT"))closed=true;pos=end;
  }
  if(!ended||pos!=raw.length||!idat)throw new IOException("incomplete");
  int stride=w*ch,expected=(stride+1)*h;byte[] scan=new byte[expected+1];Inflater inflater=new Inflater();int offset=0;
  try{inflater.setInput(blocks.toByteArray());while(!inflater.finished()&&offset<scan.length){int k=inflater.inflate(scan,offset,scan.length-offset);if(k==0&&!inflater.finished())throw new IOException("inflate");offset+=k;}if(offset!=expected||!inflater.finished()||inflater.getRemaining()!=0)throw new IOException("inflate");}
  finally{inflater.end();}
  byte[] prev=new byte[stride],pixels=new byte[w*h*ch];int zero=0,partial=0,opaque=0,minx=w,miny=h,maxx=-1,maxy=-1;
  for(int y=0;y<h;y++){
   int start=y*(stride+1),f=scan[start]&255;if(f>4)throw new IOException("filter");byte[] line=Arrays.copyOfRange(scan,start+1,start+stride+1);
   if(f!=0)for(int i=0;i<stride;i++){int a=i>=ch?line[i-ch]&255:0,b=prev[i]&255,c=i>=ch?prev[i-ch]&255:0;line[i]=(byte)((line[i]&255)+(f==1?a:f==2?b:f==3?(a+b)/2:PngAlpha056.paeth(a,b,c)));}
   prev=line;System.arraycopy(line,0,pixels,y*stride,stride);
   for(int x=0;x<w;x++){
    int alpha=ch==2||ch==4?line[x*ch+ch-1]&255:255;
    if(alpha==0)zero++;else{if(alpha==255)opaque++;else partial++;minx=Math.min(minx,x);maxx=Math.max(maxx,x);miny=Math.min(miny,y);maxy=Math.max(maxy,y);}
   }
  }
  return new PngAlpha056.Decoded(w,h,ch,pixels,minx,miny,maxx,maxy,zero,partial,opaque);
 }

 static String evidence(PngAlpha056.Decoded d)throws Exception{return d.w+" "+d.h+" "+d.ch+" "+ArtifactPhoto.sha(d.pixels)+" "+d.minx+" "+d.miny+" "+d.maxx+" "+d.maxy+" "+d.zero+" "+d.partial+" "+d.opaque;}
 static byte[] read(File root,String name)throws Exception{return Files.readAllBytes(new File(root,name).toPath());}
 public static void main(String[] args)throws Exception{
  File root=new File(args[0]);byte[] large=read(root,"large.png");String hash=ArtifactPhoto.sha(large);
  yes(evidence(oldDecode(large)).equals(evidence(PngAlpha056.decode(large))),"warm equality");
  long[] oa=new long[5],na=new long[5],ot=new long[5],nt=new long[5];
  for(int i=0;i<5;i++){
   long a=allocated(),t=System.nanoTime();PngAlpha056.Decoded before=oldDecode(large);ot[i]=System.nanoTime()-t;oa[i]=allocated()-a;
   a=allocated();t=System.nanoTime();PngAlpha056.Decoded after=PngAlpha056.decode(large);nt[i]=System.nanoTime()-t;na[i]=allocated()-a;yes(evidence(before).equals(evidence(after))&&Arrays.equals(before.pixels,after.pixels),"pixel exact");
  }
  long o=median(oa),n=median(na);yes(o>n+6*1024*1024,"allocation saving");
  int good=0,bad=0;
  for(String row:Files.readAllLines(new File(root,"expected.tsv").toPath(),StandardCharsets.UTF_8)){
   String[] fields=row.split("\t",-1);byte[] raw=read(root,fields[0]);String expected=fields[1];
   if(expected.equals("INVALID")){
    try{PngAlpha056.decode(raw);throw new AssertionError("accepted "+fields[0]);}catch(Exception held){}
    try{oldDecode(raw);throw new AssertionError("old accepted "+fields[0]);}catch(Exception held){}bad++;
   }else{yes(evidence(PngAlpha056.decode(raw)).equals(expected),"expected "+fields[0]);yes(evidence(oldDecode(raw)).equals(expected),"old expected "+fields[0]);good++;}
  }
  yes(good==80&&bad==10,"all fixtures checked");yes(ArtifactPhoto.sha(read(root,"large.png")).equals(hash)&&ArtifactPhoto.sha(large).equals(hash),"source unchanged");
  System.out.println("PNG stream069 native source="+large.length+" old_alloc="+o+" new_alloc="+n+" old_ns="+median(ot)+" new_ns="+median(nt)+" "+good+" exact filters/channels/split/zero IDAT + "+bad+" malformed rejected PASS");
 }
}
