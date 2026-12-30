package pl.localagent.ai;
import java.io.*;
import java.util.regex.*;
final class NormalAudit059 {
 static final int LIMIT=8*1024*1024;
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|pokaż|pokaz)\\s+(?:wektory|długości|dlugosci)\\s+(?:mapy\\s+normalnej|normalnych)\\s+RGB\\s+w\\s+pliku\\s+([A-Za-z0-9_./-]{1,160}\\.png)[?!]?").matcher(text.trim());return m.matches()?m.group(1):null;}
 static String report(byte[] raw)throws Exception{PngAlpha056.Decoded d=PngAlpha056.decode(raw);if(d.ch!=3&&d.ch!=4)throw new IOException("RGB");int total=0,unit=0,shorts=0,longs=0,zero=0,zneg=0,transparent=0,partial=0;for(int i=0;i<d.pixels.length;i+=d.ch){if(d.ch==4&&(d.pixels[i+3]&255)==0){transparent++;continue;}if(d.ch==4&&(d.pixels[i+3]&255)!=255)partial++;total++;int x=2*(d.pixels[i]&255)-255,y=2*(d.pixels[i+1]&255)-255,z=2*(d.pixels[i+2]&255)-255,ss=x*x+y*y+z*z;if(100*ss<81*65025)shorts++;else if(100*ss>121*65025)longs++;else unit++;if(25*ss<65025)zero++;if(z<0)zneg++;}
 return "Normalna RGB "+d.w+" × "+d.h+": sprawdzone piksele "+total+"; długość 0,9–1,1: "+unit+", za krótkie "+shorts+", za długie "+longs+"; bliskie zeru (<0,2): "+zero+", ujemne Z: "+zneg+". Pominięte całkowicie przezroczyste "+transparent+", częściowo przezroczyste wliczone "+partial+".\nSurowe próbki RGB jako XYZ (2·kanał/255−1). To kontrola danych, nie ocena oświetlenia ani zgodności konwencji +Y/−Y. Nie sprawdzam kodowania dwukanałowego, skompresowanego ani przestrzeni koloru. Bez zmian.";}
}
