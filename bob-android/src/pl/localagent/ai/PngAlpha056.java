package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
import java.nio.*;
final class PngAlpha056{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:przezroczystość|przezroczystosc|kanał\\s+alfa|kanal\\s+alfa)\\s+(?:obrazu|tekstury|png)\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static int paeth(int a,int b,int c){int p=a+b-c,pa=Math.abs(p-a),pb=Math.abs(p-b),pc=Math.abs(p-c);return pa<=pb&&pa<=pc?a:pb<=pc?b:c;}
 static final class Decoded{final int w,h,ch,minx,miny,maxx,maxy,zero,partial,opaque;final byte[] pixels;Decoded(int w,int h,int ch,byte[] pixels,int minx,int miny,int maxx,int maxy,int zero,int partial,int opaque){this.w=w;this.h=h;this.ch=ch;this.pixels=pixels;this.minx=minx;this.miny=miny;this.maxx=maxx;this.maxy=maxy;this.zero=zero;this.partial=partial;this.opaque=opaque;}}
 /** Sequential IDAT feeder over the same already CRC-checked PNG bytes. */
 static final class InflateRows implements AutoCloseable{
  final byte[] raw;final Inflater inflater=new Inflater();int pos=8;
  InflateRows(byte[] raw){this.raw=raw;}
  boolean nextInput(){
   while(pos+12<=raw.length){
    int n=ByteBuffer.wrap(raw,pos,4).getInt(),start=pos+8;
    boolean idat=raw[pos+4]=='I'&&raw[pos+5]=='D'&&raw[pos+6]=='A'&&raw[pos+7]=='T';
    pos=start+n+4;
    if(idat&&n>0){inflater.setInput(raw,start,n);return true;}
   }return false;
  }
  void row(byte[] line)throws Exception{
   int off=0;
   while(off<line.length){
    if(inflater.finished())throw new IOException("inflate");
    boolean supplied=!inflater.needsInput()||nextInput();
    int n=inflater.inflate(line,off,line.length-off);
    if(n==0&&!inflater.finished()&&(!supplied||!inflater.needsInput()))throw new IOException("inflate");
    off+=n;
   }
  }
  void finish()throws Exception{
   byte[] extra=new byte[1];
   while(!inflater.finished()){
    boolean supplied=!inflater.needsInput()||nextInput();
    int n=inflater.inflate(extra);
    if(n>0||n==0&&!inflater.finished()&&(!supplied||!inflater.needsInput()))throw new IOException("inflate");
   }
   if(inflater.getRemaining()!=0||nextInput())throw new IOException("inflate");
  }
  @Override public void close(){inflater.end();}
 }
 interface Row{void accept(int y,int w,int h,int ch,byte[] line)throws Exception;}
 static Decoded decode(byte[] raw)throws Exception{return decode(raw,null,true);}
 static Decoded scan(byte[] raw,Row consumer)throws Exception{return decode(raw,consumer,false);}
 private static Decoded decode(byte[] raw,Row consumer,boolean keepPixels)throws Exception{
  if(raw.length<33||raw.length>8*1024*1024)throw new IOException("limit");long[] d=PngInfo052.dimensions(Arrays.copyOf(raw,33));int w=(int)d[0],h=(int)d[1],color=(int)d[3],ch=color==0?1:color==2?3:color==4?2:color==6?4:0;
  if(ch==0||d[2]!=8||raw[28]!=0||(long)w*h>1024*1024)throw new IOException("unsupported");
  int pos=8;boolean idat=false,closed=false,ended=false;
  while(pos+12<=raw.length){
   long nLong=Integer.toUnsignedLong(ByteBuffer.wrap(raw,pos,4).getInt()),endLong=(long)pos+12+nLong;if(endLong>raw.length)throw new IOException("truncated");int n=(int)nLong,end=(int)endLong;
   String kind=new String(raw,pos+4,4,java.nio.charset.StandardCharsets.US_ASCII);CRC32 crc=new CRC32();crc.update(raw,pos+4,4+n);if(crc.getValue()!=Integer.toUnsignedLong(ByteBuffer.wrap(raw,end-4,4).getInt()))throw new IOException("crc");
   if(Arrays.asList("tRNS","acTL","fcTL","fdAT").contains(kind))throw new IOException("unsupported");
   if(kind.equals("IHDR")){if(pos!=8||n!=13)throw new IOException("header");}
   else if(kind.equals("IDAT")){if(closed)throw new IOException("IDAT");idat=true;}
   else if(kind.equals("IEND")){if(n!=0)throw new IOException("IEND");ended=true;pos=end;break;}
   else if(Character.isUpperCase(kind.charAt(0))&&!kind.equals("PLTE"))throw new IOException("critical");
   if(idat&&!kind.equals("IDAT"))closed=true;pos=end;
  }
  if(!ended||pos!=raw.length||!idat)throw new IOException("incomplete");
  int stride=w*ch;
  byte[] prev=new byte[stride],pixels=keepPixels?new byte[w*h*ch]:null;boolean hasAlpha=ch==2||ch==4;int zero=0,partial=0,opaque=hasAlpha?0:w*h,minx=hasAlpha?w:0,miny=hasAlpha?h:0,maxx=hasAlpha?-1:w-1,maxy=hasAlpha?-1:h-1;
  try(InflateRows rows=new InflateRows(raw)){
  byte[] scanline=new byte[stride+1],line=new byte[stride];
  for(int y=0;y<h;y++){
   rows.row(scanline);int f=scanline[0]&255;if(f>4)throw new IOException("filter");System.arraycopy(scanline,1,line,0,stride);
   if(f!=0)for(int i=0;i<stride;i++){int a=i>=ch?line[i-ch]&255:0,b=prev[i]&255,c=i>=ch?prev[i-ch]&255:0;line[i]=(byte)((line[i]&255)+(f==1?a:f==2?b:f==3?(a+b)/2:paeth(a,b,c)));}
   if(pixels!=null)System.arraycopy(line,0,pixels,y*stride,stride);
   if(hasAlpha)for(int x=0;x<w;x++){
    int alpha=line[x*ch+ch-1]&255;
    if(alpha==0)zero++;else{if(alpha==255)opaque++;else partial++;minx=Math.min(minx,x);maxx=Math.max(maxx,x);miny=Math.min(miny,y);maxy=Math.max(maxy,y);}
   }
   // Ephemeral read-only scan row; no result published before finish().
   if(consumer!=null)consumer.accept(y,w,h,ch,line);
   byte[] swap=prev;prev=line;line=swap;
  }
  rows.finish();
  }
  return new Decoded(w,h,ch,pixels,minx,miny,maxx,maxy,zero,partial,opaque);
 }
 static String report(byte[] raw)throws Exception{
  Decoded d=scan(raw,null);int w=d.w,h=d.h,minx=d.minx,miny=d.miny,maxx=d.maxx,maxy=d.maxy,zero=d.zero,partial=d.partial,opaque=d.opaque;
  String box=maxx>=0?"x "+minx+"–"+maxx+", y "+miny+"–"+maxy:"brak widocznych pikseli";
  return "PNG "+w+" × "+h+": całkowicie przezroczyste "+zero+", częściowo przezroczyste "+partial+", nieprzezroczyste "+opaque+" (z "+w*h+").\nObszar alfa > 0: "+box+". Współrzędne od zera, lewy górny róg.\nDokładna analiza kanału alfa obsługiwanego PNG; bez przerabiania obrazu.";
 }
}
