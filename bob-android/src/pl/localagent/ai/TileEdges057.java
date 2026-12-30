package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class TileEdges057{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|porównaj|porownaj)\\s+(?:łączenie|laczenie|krawędzie|krawedzie)\\s+tekstury\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static long[] stats(PngAlpha056.Decoded d,boolean lr){
  long count=0,total=0,peak=0;int len=lr?d.h:d.w;
  for(int j=0;j<len;j++){
   int a=lr?j*d.w:j,b=lr?j*d.w+d.w-1:(d.h-1)*d.w+j;int pm=0;
   for(int i=0;i<d.ch;i++){int v=Math.abs((d.pixels[a*d.ch+i]&255)-(d.pixels[b*d.ch+i]&255));total+=v;pm=Math.max(pm,v);}
   if(pm>0)count++;peak=Math.max(peak,pm);
  }return new long[]{count,total,peak};
 }
 static String report(byte[] raw)throws Exception{
  PngAlpha056.Decoded d=PngAlpha056.decode(raw);if(d.w<2||d.h<2)throw new IOException("dimensions");
  long[] a=stats(d,true),b=stats(d,false);
  return String.format(Locale.ROOT,"PNG %d × %d, kanały %d. Lewa–prawa: różne pary %d/%d, średnia różnica %.2f, maks. %d. Góra–dół: różne pary %d/%d, średnia różnica %.2f, maks. %d.\nPorównuję surowe próbki kanałów 0–255 (w tym alfa, jeśli istnieje). To wskazówka dotycząca szwu, nie potwierdzenie bezszwowości ani ocena wyglądu w grze. Oryginał bez zmian.",d.w,d.h,d.ch,a[0],d.h,(double)a[1]/(d.h*d.ch),a[2],b[0],d.w,(double)b[1]/(d.w*d.ch),b[2]);
 }
}
