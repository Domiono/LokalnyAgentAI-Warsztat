package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class PngChannel059 {
 static final int LIMIT=8*1024*1024;
 static String[] request(String s){Matcher m=Pattern.compile("(?iu)(?:wyodrębnij|wyodrebnij|wydziel)\\s+(?:kanał|kanal)\\s+([RGBA])\\s+z\\s+([A-Za-z0-9_./-]{1,160}\\.png)\\s+(?:jako|do)\\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,80}\\.png)[?!]?").matcher(s.trim());return m.matches()?new String[]{m.group(1).toUpperCase(Locale.ROOT),m.group(2),m.group(3)}:null;}
 static final class Result{final byte[] data;final int w,h;Result(byte[] a,int x,int y){data=a;w=x;h=y;}}
 static Result convert(byte[] raw,String channel)throws Exception{PngAlpha056.Decoded d=PngAlpha056.decode(raw);int ch=d.ch,w=d.w,h=d.h;if(channel.length()!=1||!"RGBA".contains(channel)||(!"A".equals(channel)&&ch!=3&&ch!=4)||("A".equals(channel)&&ch!=2&&ch!=4))throw new IOException("channel");int idx="A".equals(channel)?ch-1:"RGB".indexOf(channel);byte[] expected=new byte[w*h];for(int i=0;i<expected.length;i++)expected[i]=d.pixels[i*ch+idx];ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream b=new DataOutputStream(header)){b.writeInt(w);b.writeInt(h);b.write(new byte[]{8,0,0,0,0});}ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<h;y++){z.write(0);z.write(expected,y*w,w);}}ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream out=new DataOutputStream(bytes)){out.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(out,"IHDR",header.toByteArray());TrimPng056.chunk(out,"IDAT",compressed.toByteArray());TrimPng056.chunk(out,"IEND",new byte[0]);}byte[] result=bytes.toByteArray();PngAlpha056.Decoded check=PngAlpha056.decode(result);if(check.w!=w||check.h!=h||check.ch!=1||!Arrays.equals(check.pixels,expected))throw new IOException("verification");return new Result(result,w,h);}
 static String report(String[] req,Result r){return "Zapisano osobny PNG "+req[2]+": kanał "+req[0]+", "+r.w+" × "+r.h+", skala szarości 8-bit. Dokładne wartości próbek, bez konwersji barw ani metadanych koloru. Oryginał bez zmian.";}
}
