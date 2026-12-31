package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.util.zip.*;
final class TextureEdgesRepair062{
 static final String BAD="Nie przygotowałem kopii. Wymagam nieprzezroczystego PNG RGB lub szarości 8-bit, bez przeplotu, do 1 MP; pas 1–64 px i najwyżej połowa wymiaru.";
 static String[] request(String t){Matcher m=Pattern.compile("(?iu)(?:wyrównaj|wyrownaj|wygładź|wygladz)\\s+(?:krawędzie|krawedzie)\\s+tekstury\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)\\s+pas\\s+([0-9]{1,2})\\s*px[?!]?").matcher(t.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static void pair(byte[] q,int a,int b,int c,int k,int n){for(int j=0;j<c;j++){int x=q[a+j]&255,y=q[b+j]&255,weight=n-k,den=2*n;q[a+j]=(byte)((x*(den-weight)+y*weight+den/2)/den);q[b+j]=(byte)((y*(den-weight)+x*weight+den/2)/den);}}
 static NormalY057.Result convert(byte[] raw,int n)throws Exception{
  PngAlpha056.Decoded d=PngAlpha056.decode(raw);int w=d.w,h=d.h,c=d.ch;if(c!=1&&c!=3&&c!=4||d.zero>0||d.partial>0||n<1||n>64||2*n>Math.min(w,h))throw new IOException(BAD);
  byte[] q=d.pixels.clone();for(int y=0;y<h;y++)for(int k=0;k<n;k++)pair(q,(y*w+k)*c,(y*w+w-1-k)*c,c,k,n);
  for(int x=0;x<w;x++)for(int k=0;k<n;k++)pair(q,(k*w+x)*c,((h-1-k)*w+x)*c,c,k,n);
  for(int y=0;y<h;y++)for(int k=0;k<c;k++)if(q[y*w*c+k]!=q[(y*w+w-1)*c+k])throw new IOException(BAD);
  for(int x=0;x<w*c;x++)if(q[x]!=q[(h-1)*w*c+x])throw new IOException(BAD);
  ByteArrayOutputStream header=new ByteArrayOutputStream();try(DataOutputStream b=new DataOutputStream(header)){b.writeInt(w);b.writeInt(h);b.write(new byte[]{8,(byte)(c==1?0:c==3?2:6),0,0,0});}
  ByteArrayOutputStream compressed=new ByteArrayOutputStream();try(DeflaterOutputStream z=new DeflaterOutputStream(compressed)){for(int y=0;y<h;y++){z.write(0);z.write(q,y*w*c,w*c);}}
  ByteArrayOutputStream bytes=new ByteArrayOutputStream();try(DataOutputStream out=new DataOutputStream(bytes)){out.write(new byte[]{(byte)137,80,78,71,13,10,26,10});TrimPng056.chunk(out,"IHDR",header.toByteArray());TrimPng056.chunk(out,"IDAT",compressed.toByteArray());TrimPng056.chunk(out,"IEND",new byte[0]);}
  byte[] result=bytes.toByteArray();PngAlpha056.Decoded check=PngAlpha056.decode(result);if(check.w!=w||check.h!=h||check.ch!=c||!Arrays.equals(check.pixels,q))throw new IOException(BAD);return new NormalY057.Result(result,w,h);
 }
 static String answer(int w,int h,int n){return "Przygotowałem kopię tekstury "+w+" × "+h+", pas "+n+" px. Przeciwległe krawędzie mają identyczne próbki; środek poza pasami bez zmian. To wyrównanie krawędzi, nie gwarancja niewidocznego wzoru. Stosuj do koloru lub map w szarościach, nie do map normalnych RGB. Metadane pominięte; oryginał bez zmian. Zapisz kopię poniżej.";}
}
