package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class PbrPack057{
 static String[] request(String text){
  String p="([A-Za-z0-9_./-]{1,160}\\.png)";
  Matcher m=Pattern.compile("(?iu)(?:spakuj|połącz|polacz)\\s+mapy\\s+pbr\\s+ao\\s+"+p+"\\s+roughness\\s+"+p+"\\s+metallic\\s+"+p+"[?!]?").matcher(text.trim());
  return m.matches()?new String[]{m.group(1),m.group(2),m.group(3)}:null;
 }
 interface Reader{byte[] get(int i)throws Exception;}
 static final class Result{final byte[] data;final int w,h;Result(byte[] data,int w,int h){this.data=data;this.w=w;this.h=h;}}
 static Result pack(Reader reader)throws Exception{
  int w=0,h=0;byte[][] samples=new byte[3][];
  for(int i=0;i<3;i++){PngAlpha056.Decoded d=PngAlpha056.decode(reader.get(i));if(d.ch!=1||(i>0&&(d.w!=w||d.h!=h)))throw new IOException("grayscale dimensions");w=d.w;h=d.h;samples[i]=d.pixels;}
  byte[] expected=new byte[w*h*3];for(int i=0;i<w*h;i++)for(int j=0;j<3;j++)expected[i*3+j]=samples[j][i];
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream b=new DataOutputStream(header)){b.writeInt(w);b.writeInt(h);b.write(new byte[]{8,2,0,0,0});}
  ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<h;y++){z.write(0);z.write(expected,y*w*3,w*3);}}
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream out=new DataOutputStream(bytes)){out.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(out,"IHDR",header.toByteArray());TrimPng056.chunk(out,"IDAT",compressed.toByteArray());TrimPng056.chunk(out,"IEND",new byte[0]);}
  byte[] result=bytes.toByteArray();PngAlpha056.Decoded check=PngAlpha056.decode(result);if(check.w!=w||check.h!=h||check.ch!=3||!Arrays.equals(check.pixels,expected))throw new IOException("verification");return new Result(result,w,h);
 }
}
