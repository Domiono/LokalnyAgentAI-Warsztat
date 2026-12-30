package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class NormalY057{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:odwróć|odwroc)\\s+(?:kanał|kanal)\\s+y\\s+mapy\\s+normalnej\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static final class Result{final byte[] data;final int w,h;Result(byte[] data,int w,int h){this.data=data;this.w=w;this.h=h;}}
 static Result convert(byte[] raw)throws Exception{
  PngAlpha056.Decoded d=PngAlpha056.decode(raw);if(d.ch!=3&&d.ch!=4)throw new IOException("RGB/RGBA");byte[] expected=d.pixels.clone();
  for(int i=1;i<expected.length;i+=d.ch)expected[i]=(byte)(255-(expected[i]&255));
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream b=new DataOutputStream(header)){b.writeInt(d.w);b.writeInt(d.h);b.write(new byte[]{8,(byte)(d.ch==3?2:6),0,0,0});}
  ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<d.h;y++){z.write(0);z.write(expected,y*d.w*d.ch,d.w*d.ch);}}
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream out=new DataOutputStream(bytes)){out.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(out,"IHDR",header.toByteArray());TrimPng056.chunk(out,"IDAT",compressed.toByteArray());TrimPng056.chunk(out,"IEND",new byte[0]);}
  byte[] result=bytes.toByteArray();PngAlpha056.Decoded check=PngAlpha056.decode(result);if(check.w!=d.w||check.h!=d.h||check.ch!=d.ch||!Arrays.equals(check.pixels,expected))throw new IOException("verification");return new Result(result,d.w,d.h);
 }
}
