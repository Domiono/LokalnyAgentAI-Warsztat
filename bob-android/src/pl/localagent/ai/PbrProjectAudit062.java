package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class PbrProjectAudit062{
 static final String[] NAMES={"basecolor","normal","roughness","height"};
 static final String BAD="Nie potwierdziłem kompletu map. Wskaż folder z basecolor.png, normal.png, roughness.png i height.png (PNG 8-bit, bez przeplotu, maks. 1 MP każda).";
 static String request(String t){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz|przeanalizuj)\\s+(?:materiał|material)(?:u)?\\s+pbr\\s+w\\s+folderze\\s+([A-Za-z0-9_./-]{1,125})[?!]?").matcher(t.trim());return !m.matches()?null:SceneSummary053.printable("res://"+m.group(1))?m.group(1):"";}
 interface Read{byte[] read(String p)throws Exception;}
 static long mip(int w,int h){long n=0;while(true){n+=4L*w*h;if(w==1&&h==1)return n;w=Math.max(1,w/2);h=Math.max(1,h/2);}}
 static int diff(byte[] p,int a,int b,int c){int v=0;for(int k=0;k<c;k++)v=Math.max(v,Math.abs((p[a+k]&255)-(p[b+k]&255)));return v;}
 static final class Metrics implements PngAlpha056.Row{
  final String name;byte[] first;long x,y;int lo=255,hi=0,bad,negative;
  Metrics(String name){this.name=name;}
  @Override public void accept(int index,int w,int h,int c,byte[] line){
   x+=diff(line,0,(w-1)*c,c);
   if(index==0)first=Arrays.copyOf(line,line.length);
   if(index==h-1)for(int i=0;i<w;i++){int v=0;for(int k=0;k<c;k++)v=Math.max(v,Math.abs((first[i*c+k]&255)-(line[i*c+k]&255)));y+=v;}
   if((name.equals("roughness")||name.equals("height"))&&c==1)for(byte b:line){lo=Math.min(lo,b&255);hi=Math.max(hi,b&255);}
   if(name.equals("normal")&&(c==3||c==4))for(int i=0;i<line.length;i+=c){
    int a=2*(line[i]&255)-255,b=2*(line[i+1]&255)-255,z=2*(line[i+2]&255)-255,n=a*a+b*b+z*z;
    if(n*25<16*65025||n*25>36*65025)bad++;if(z<0)negative++;
   }
  }
 }
 static String run(String folder,Read read)throws Exception{
  if(folder.isEmpty())throw new IOException(BAD);
  StringBuilder out=new StringBuilder("Kontrola czterech lokalnych map PBR.");Set<String> dims=new HashSet<>();long total=0;
  for(String name:NAMES){Metrics m=new Metrics(name);PngAlpha056.Decoded d=PngAlpha056.scan(read.read(folder+"/"+name+".png"),m);int w=d.w,h=d.h,c=d.ch;dims.add(w+"x"+h);total+=mip(w,h);
   out.append("\n").append(name).append(": ").append(w).append(" × ").append(h).append(", kanały ").append(c).append("; różnica krawędzi X ").append(m.x).append("/").append(h).append(", Y ").append(m.y).append("/").append(w).append(" (suma/ liczba par).");
   if(d.zero+d.partial>0)out.append("\n  Alfa < 255: ").append(d.zero+d.partial).append(" pikseli.");
   if(name.equals("roughness")||name.equals("height")){if(c==1){out.append("\n  Zakres danych: ").append(m.lo).append("–").append(m.hi).append(" z 255.").append(m.lo==m.hi?" Jednolita mapa.":"");}else out.append("\n  Nie jest jednokanałową mapą danych; sprawdź import i kanał.");}
   if(name.equals("normal")){if(c!=3&&c!=4)out.append("\n  Nie jest mapą RGB/RGBA; nie oceniam wektorów.");else{out.append("\n  Długość wektora poza 0.8–1.2: ").append(m.bad).append("/").append(w*h).append("; ujemny Z: ").append(m.negative).append("/").append(w*h).append(".");}}
  }
  out.append(dims.size()!=1?"\nMapy mają różne wymiary; sprawdź zamierzony poziom szczegółowości i dopasowanie UV.":"\nWszystkie mapy mają te same wymiary.");
  return out.append("\nŁączny szacunek RGBA8 z pełnymi mipmapami: ").append(total).append(" B przed kompresją GPU.\nRóżnica krawędzi to pomiar, nie automatyczny dowód widocznego szwu. Jednolita mapa może być zamierzona; nie rozpoznaję konwencji Y ani przestrzeni barw. Bez zmian i bez testu GPU.").toString();
 }
}
