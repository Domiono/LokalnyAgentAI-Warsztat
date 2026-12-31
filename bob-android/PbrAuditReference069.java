package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class PbrAuditReference069{
 static final String[] NAMES={"basecolor","normal","roughness","height"};
 static final String BAD="Nie potwierdziłem kompletu map. Wskaż folder z basecolor.png, normal.png, roughness.png i height.png (PNG 8-bit, bez przeplotu, maks. 1 MP każda).";
 static String request(String t){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|przeanalizuj)\\s+(?:materiał|material)(?:u)?\\s+pbr\\s+w\\s+folderze\\s+([A-Za-z0-9_./-]{1,125})[?!]?").matcher(t.trim());return !m.matches()?null:SceneSummary053.printable("res://"+m.group(1))?m.group(1):"";}
 interface Read{byte[] read(String p)throws Exception;}
 static long mip(int w,int h){long n=0;while(true){n+=4L*w*h;if(w==1&&h==1)return n;w=Math.max(1,w/2);h=Math.max(1,h/2);}}
 static int diff(byte[] p,int a,int b,int c){int v=0;for(int k=0;k<c;k++)v=Math.max(v,Math.abs((p[a+k]&255)-(p[b+k]&255)));return v;}
 static String run(String folder,Read read)throws Exception{
  if(folder.isEmpty())throw new IOException(BAD);
  StringBuilder out=new StringBuilder("Kontrola czterech lokalnych map PBR.");Set<String> dims=new HashSet<>();long total=0;
  for(String name:NAMES){PngAuditReference069.Decoded d=PngAuditReference069.decode(read.read(folder+"/"+name+".png"));int w=d.w,h=d.h,c=d.ch;byte[] p=d.pixels;dims.add(w+"x"+h);total+=mip(w,h);long x=0,y=0;
   for(int i=0;i<h;i++)x+=diff(p,i*w*c,(i*w+w-1)*c,c);
   for(int i=0;i<w;i++)y+=diff(p,i*c,((h-1)*w+i)*c,c);
   out.append("\n").append(name).append(": ").append(w).append(" × ").append(h).append(", kanały ").append(c).append("; różnica krawędzi X ").append(x).append("/").append(h).append(", Y ").append(y).append("/").append(w).append(" (suma/ liczba par).");
   if(d.zero+d.partial>0)out.append("\n  Alfa < 255: ").append(d.zero+d.partial).append(" pikseli.");
   if(name.equals("roughness")||name.equals("height")){if(c==1){int lo=255,hi=0;for(byte b:p){lo=Math.min(lo,b&255);hi=Math.max(hi,b&255);}out.append("\n  Zakres danych: ").append(lo).append("–").append(hi).append(" z 255.").append(lo==hi?" Jednolita mapa.":"");}else out.append("\n  Nie jest jednokanałową mapą danych; sprawdź import i kanał.");}
   if(name.equals("normal")){if(c!=3&&c!=4)out.append("\n  Nie jest mapą RGB/RGBA; nie oceniam wektorów.");else{int bad=0,negative=0;for(int i=0;i<p.length;i+=c){int a=2*(p[i]&255)-255,b=2*(p[i+1]&255)-255,z=2*(p[i+2]&255)-255,n=a*a+b*b+z*z;if(n*25<16*65025||n*25>36*65025)bad++;if(z<0)negative++;}out.append("\n  Długość wektora poza 0.8–1.2: ").append(bad).append("/").append(w*h).append("; ujemny Z: ").append(negative).append("/").append(w*h).append(".");}}
  }
  out.append(dims.size()!=1?"\nMapy mają różne wymiary; sprawdź zamierzony poziom szczegółowości i dopasowanie UV.":"\nWszystkie mapy mają te same wymiary.");
  return out.append("\nŁączny szacunek RGBA8 z pełnymi mipmapami: ").append(total).append(" B przed kompresją GPU.\nRóżnica krawędzi to pomiar, nie automatyczny dowód widocznego szwu. Jednolita mapa może być zamierzona; nie rozpoznaję konwencji Y ani przestrzeni barw. Bez zmian i bez testu GPU.").toString();
 }
}
