package pl.localagent.ai;
import java.io.*;
import java.util.regex.*;
import org.json.*;
final class PbrProjectPreview062{
 static final String BAD="Nie przygotowałem podglądu PBR. Wymagam czterech nieprzezroczystych PNG 8-bit w jednym folderze, o tych samych kwadratowych wymiarach 2–1024: basecolor i normal RGB/RGBA, roughness i height w szarościach. Normalna OpenGL +Y musi mieć dodatni Z i poprawną długość.";
 static String[] request(String t){
  Matcher m=Pattern.compile("(?iu)(?:pokaż|pokaz|zwizualizuj)\\s+(?:materiał|material)\\s+PBR\\s+z\\s+folderu\\s+([A-Za-z0-9_./-]{1,125})\\s+na\\s+kuli(?:\\s+(metal|dielektryk))?[?!]?").matcher(t.trim());
  return m.matches()&&SceneSummary053.printable("res://"+m.group(1))?new String[]{m.group(1),"metal".equalsIgnoreCase(m.group(2))?"metal":"dielektryk"}:null;
 }
 static GlbPreview060.Result run(String folder,boolean metal,PbrProjectAudit062.Read read)throws Exception{
  PbrVerify054.Material material=null;int n=0;
  for(int i=0;i<4;i++){PngAlpha056.Decoded d=PngAlpha056.decode(read.read(folder+"/"+PbrProjectAudit062.NAMES[i]+".png"));int wanted=i<2?3:1;
   if(d.w!=d.h||d.w<2||d.w>1024||(i>0&&n!=d.w)||d.zero+d.partial>0||(wanted==3?d.ch!=3&&d.ch!=4:d.ch!=1))throw new IOException(BAD);
   if(i==0){n=d.w;material=new PbrVerify054.Material(n,new JSONObject().put("kind",metal?"metal":"dielektryk"));}
   byte[] scan=new byte[n*(n*wanted+1)];
   for(int y=0;y<n;y++)for(int x=0;x<n;x++){int pos=(y*n+x)*d.ch,off=y*(n*wanted+1)+1+x*wanted;
    if(i==1){int a=2*(d.pixels[pos]&255)-255,b=2*(d.pixels[pos+1]&255)-255,c=2*(d.pixels[pos+2]&255)-255,sq=a*a+b*b+c*c;if(c<=0||sq*25<16*65025||sq*25>36*65025)throw new IOException(BAD);}
    System.arraycopy(d.pixels,pos,scan,off,wanted);}
   material.maps[i]=scan;
  }
  byte[] png=BoardPng056.board(PbrSphere059.render(material,"lewej"),PbrSphere059.render(material,"prawej")).data;
  String answer="Podgląd rzeczywistych czterech map PBR "+n+" × "+n+" z folderu: światło z lewej na lewej kuli, z prawej na prawej. Tryb "+(metal?"metal":"dielektryk (niemetal)")+", założenie OpenGL +Y, basecolor sRGB, mapy danych liniowe. Uproszczone oświetlenie CPU, nie render silnika ani fotorealistyczna generacja. Oryginały bez zmian.";
  return new GlbPreview060.Result(png,answer);
 }
}
