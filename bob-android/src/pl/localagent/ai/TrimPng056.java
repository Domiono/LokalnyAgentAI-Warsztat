package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class TrimPng056{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:przytnij|usuń|usun)\\s+(?:przezroczyste\\s+marginesy|przezroczyste\\s+obramowanie)\\s+(?:w\\s+)?pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static final class Result{final byte[] data;final int w,h,tw,th,x,y;Result(byte[] d,int w,int h,int tw,int th,int x,int y){data=d;this.w=w;this.h=h;this.tw=tw;this.th=th;this.x=x;this.y=y;}}
 static void chunk(DataOutputStream out,String name,byte[] data)throws IOException{
  byte[] kind=name.getBytes(java.nio.charset.StandardCharsets.US_ASCII);CRC32 crc=new CRC32();crc.update(kind);crc.update(data);out.writeInt(data.length);out.write(kind);out.write(data);out.writeInt((int)crc.getValue());
 }
 static Result crop(byte[] raw)throws Exception{
  PngAlpha056.Decoded d=PngAlpha056.decode(raw);if(d.ch!=4||d.maxx<0)throw new IOException("RGBA/visible");
  int tw=d.maxx-d.minx+1,th=d.maxy-d.miny+1;if(tw==d.w&&th==d.h)throw new IOException("no margins");
  byte[] expected=new byte[tw*th*4];for(int y=0;y<th;y++)System.arraycopy(d.pixels,((d.miny+y)*d.w+d.minx)*4,expected,y*tw*4,tw*4);
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream b=new DataOutputStream(header)){b.writeInt(tw);b.writeInt(th);b.write(new byte[]{8,6,0,0,0});}
  ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<th;y++){z.write(0);z.write(expected,y*tw*4,tw*4);}}
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream out=new DataOutputStream(bytes)){out.write(new byte[]{(byte)137,80,78,71,13,10,26,10});chunk(out,"IHDR",header.toByteArray());chunk(out,"IDAT",compressed.toByteArray());chunk(out,"IEND",new byte[0]);}
  byte[] result=bytes.toByteArray();PngAlpha056.Decoded check=PngAlpha056.decode(result);if(check.w!=tw||check.h!=th||check.ch!=4||!Arrays.equals(check.pixels,expected))throw new IOException("verification");
  return new Result(result,d.w,d.h,tw,th,d.minx,d.miny);
 }
}
