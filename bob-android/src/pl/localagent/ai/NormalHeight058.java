package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class NormalHeight058 {
 static final int CAP=8*1024*1024;
 static String[] request(String s){Matcher m=Pattern.compile("(?iu)(?:zrób|zrob|utwórz|utworz)\\s+map(?:ę|e)\\s+normaln(?:ą|a)\\s+z\\s+mapy\\s+wysoko(?:ś|s)ci\\s+([A-Za-z0-9_./-]{1,160}\\.png)\\s+jako\\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.png)\\s+(?:siła|sila)\\s+([1-8])(?:\\s+(bezszwowa))?[?!]?").matcher(s.trim());return m.matches()?new String[]{m.group(1),m.group(2),m.group(3),m.group(4)==null?"":"tile"}:null;}
 static final class Result{final byte[] data;final int w,h;Result(byte[] a,int w,int h){data=a;this.w=w;this.h=h;}}
 static double sample(byte[] height,int w,int h,int x,int y,boolean tile){if(tile){x=Math.floorMod(x,w-1);y=Math.floorMod(y,h-1);}else{x=Math.min(w-1,Math.max(0,x));y=Math.min(h-1,Math.max(0,y));}return (height[y*w+x]&255)/255.0;}
 static Result convert(byte[] raw,int strength,boolean tile)throws Exception{PngAlpha056.Decoded d=PngAlpha056.decode(raw);int w=d.w,h=d.h,ch=d.ch;if(w<2||h<2||strength<1||strength>8)throw new IOException("size or strength");byte[] heights=new byte[w*h];for(int i=0;i<w*h;i++){int j=i*ch;byte v=d.pixels[j];if(ch>=3&&(d.pixels[j+1]!=v||d.pixels[j+2]!=v)||(ch==2||ch==4)&&(d.pixels[j+ch-1]&255)!=255)throw new IOException("grayscale opaque");heights[i]=v;}
  if(tile){if(w<3||h<3)throw new IOException("edges");for(int y=0;y<h;y++)if(heights[y*w]!=heights[y*w+w-1])throw new IOException("edges");for(int x=0;x<w;x++)if(heights[x]!=heights[(h-1)*w+x])throw new IOException("edges");}
  byte[] normal=new byte[w*h*3];for(int y=0;y<h;y++)for(int x=0;x<w;x++){double dx=(sample(heights,w,h,x+1,y,tile)-sample(heights,w,h,x-1,y,tile))*strength,dy=(sample(heights,w,h,x,y+1,tile)-sample(heights,w,h,x,y-1,tile))*strength,mag=Math.sqrt(1+dx*dx+dy*dy);int j=(y*w+x)*3;normal[j]=(byte)Math.round((.5-.5*dx/mag)*255);normal[j+1]=(byte)Math.round((.5+.5*dy/mag)*255);normal[j+2]=(byte)Math.round((.5+.5/mag)*255);}
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream o=new DataOutputStream(header)){o.writeInt(w);o.writeInt(h);o.write(new byte[]{8,2,0,0,0});}ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<h;y++){z.write(0);z.write(normal,y*w*3,w*3);}}ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream o=new DataOutputStream(bytes)){o.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(o,"IHDR",header.toByteArray());TrimPng056.chunk(o,"IDAT",compressed.toByteArray());TrimPng056.chunk(o,"IEND",new byte[0]);}byte[] out=bytes.toByteArray();PngAlpha056.Decoded v=PngAlpha056.decode(out);if(v.w!=w||v.h!=h||v.ch!=3||!Arrays.equals(v.pixels,normal))throw new IOException("verify");return new Result(out,w,h);
 }
 static String report(String[] req,Result r){return "Zapisano osobną mapę normalną PNG "+req[1]+": "+r.w+" × "+r.h+", OpenGL +Y, siła "+req[2]+". "+(!req[3].isEmpty()?"Okresowe sąsiedztwo z potwierdzonymi równymi krawędziami wejścia. ":"Krawędzie liczone przez ograniczenie do obrazu. ")+"Z wyraźnie wskazanej mapy wysokości jako danych liniowych, bez zgadywania koloru ani skalowania; oryginał bez zmian.";}
}
