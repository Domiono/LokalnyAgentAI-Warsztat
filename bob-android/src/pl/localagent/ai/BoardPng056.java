package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class BoardPng056 {
 static String[] request(String s){Matcher m=Pattern.compile("(?iu)(?:zestaw|pokaż|pokaz)\\s+obrazy\\s+([A-Za-z0-9_./-]{1,160}\\.png)\\s+i\\s+([A-Za-z0-9_./-]{1,160}\\.png)\\s+obok\\s+siebie[?!]?").matcher(s.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static final class Result{final byte[] data; final int w,h;Result(byte[] d,int w,int h){data=d;this.w=w;this.h=h;}}
 static Result board(byte[] raw,byte[] other)throws Exception{
  PngAlpha056.Decoded a=PngAlpha056.decode(raw),b=PngAlpha056.decode(other);
  int w=a.w+8+b.w,h=Math.max(a.h,b.h);if((long)w*h>1024*1024)throw new IOException("limit");
  byte[] pixels=new byte[w*h*4];
  for(PngAlpha056.Decoded d:new PngAlpha056.Decoded[]{a,b}){int off=d==a?0:a.w+8;
   for(int y=0;y<d.h;y++)for(int x=0;x<d.w;x++){
    int i=(y*d.w+x)*d.ch,j=(y*w+x+off)*4;
    if(d.ch>=3){System.arraycopy(d.pixels,i,pixels,j,3);pixels[j+3]=d.ch==4?d.pixels[i+3]:(byte)255;}
    else{Arrays.fill(pixels,j,j+3,d.pixels[i]);pixels[j+3]=d.ch==2?d.pixels[i+1]:(byte)255;}
   }
  }
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream o=new DataOutputStream(header)){o.writeInt(w);o.writeInt(h);o.write(new byte[]{8,6,0,0,0});}
  ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<h;y++){z.write(0);z.write(pixels,y*w*4,w*4);}}
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream o=new DataOutputStream(bytes)){o.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(o,"IHDR",header.toByteArray());TrimPng056.chunk(o,"IDAT",compressed.toByteArray());TrimPng056.chunk(o,"IEND",new byte[0]);}
  byte[] out=bytes.toByteArray();PngAlpha056.Decoded check=PngAlpha056.decode(out);if(check.w!=w||check.h!=h||check.ch!=4||!Arrays.equals(check.pixels,pixels))throw new IOException("verify");
  return new Result(out,w,h);
 }
}
