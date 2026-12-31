package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class NormalNormalize062{
 static final String BAD="Nie przygotowałem kopii mapy normalnej. Wymagany RGB/RGBA PNG 8-bit, bez przeplotu, maks. 1 MP.";
 static String request(String t){Matcher m=Pattern.compile("(?iu)(?:znormalizuj|popraw\\s+długość|popraw\\s+dlugosc)\\s+wektor(?:y|ów|ow)\\s+mapy\\s+normalnej\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)[?!]?").matcher(t.trim());return m.matches()?m.group(1):null;}
 static class Result{byte[] data;int w,h,changed,zero,hidden;Result(byte[] a,int b,int c,int d,int e,int f){data=a;w=b;h=c;changed=d;zero=e;hidden=f;}String answer(){return "Przygotowałem znormalizowaną kopię normalnej "+w+" × "+h+". Zmienione wektory: "+changed+"; bliskie zeru pozostawione: "+zero+"; przezroczyste pominięte: "+hidden+". Zachowałem kierunki z dokładnością kwantyzacji RGB8 i alfa. Wektorów bliskich zeru nie da się wiarygodnie odtworzyć; nie zmieniam konwencji Y ani ujemnego Z. Metadane pominięte, oryginał bez zmian. Zapisz kopię poniżej.";}}
 static Result convert(byte[] raw)throws Exception{
  PngAlpha056.Decoded d=PngAlpha056.decode(raw);int c=d.ch;if(c!=3&&c!=4)throw new IOException(BAD);byte[] p=d.pixels,expected=p.clone();int changed=0,zero=0,hidden=0;
  for(int i=0;i<p.length;i+=c){if(c==4&&(p[i+3]&255)==0){hidden++;continue;}int x=2*(p[i]&255)-255,y=2*(p[i+1]&255)-255,z=2*(p[i+2]&255)-255,ss=x*x+y*y+z*z;if(ss*25<65025){zero++;continue;}
   double scale=Math.sqrt(ss);int[] v={x,y,z};boolean diff=false;for(int k=0;k<3;k++){byte q=(byte)Math.max(0,Math.min(255,(int)Math.floor((v[k]/scale+1)*127.5+.5)));expected[i+k]=q;diff|=q!=p[i+k];}if(diff)changed++;}
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream b=new DataOutputStream(header)){b.writeInt(d.w);b.writeInt(d.h);b.write(new byte[]{8,(byte)(c==3?2:6),0,0,0});}
  ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<d.h;y++){z.write(0);z.write(expected,y*d.w*c,d.w*c);}}
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream out=new DataOutputStream(bytes)){out.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(out,"IHDR",header.toByteArray());TrimPng056.chunk(out,"IDAT",compressed.toByteArray());TrimPng056.chunk(out,"IEND",new byte[0]);}
  byte[] result=bytes.toByteArray();PngAlpha056.Decoded check=PngAlpha056.decode(result);if(check.w!=d.w||check.h!=d.h||check.ch!=c||!Arrays.equals(check.pixels,expected))throw new IOException(BAD);return new Result(result,d.w,d.h,changed,zero,hidden);
 }
}
