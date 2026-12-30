package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
final class GlbCompare061{
 static final String BAD="Nie potwierdziłem porównania dwóch statycznych scen GLB. Wymagane dwa różne obsługiwane pliki GLB z lokalną geometrią; skiny, morph i nieobsługiwane rozszerzenia są wyłączone.";
 static String[] request(String text){
  Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj|zestaw)\\s+(?:modele|sceny)\\s+(?:3D\\s+)?GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+(?:i|oraz|z)\\s+([A-Za-z0-9_./-]{1,160}\\.glb)[?!]?").matcher(text.trim());
  return m.matches()?new String[]{m.group(1),m.group(2)}:null;
 }
 static String change(long a,long b){if(a==b)return "bez zmian";if(a==0)return "bez podstawy procentowej";return String.format(Locale.ROOT,"%+.1f%%",(b-a)*100.0/a).replace('.',',');}
 static String report(String a,String b,GlbScene060.Metrics x,GlbScene060.Metrics y){
  if(a.equalsIgnoreCase(b)||!x.triangleModes||!y.triangleModes)throw new IllegalArgumentException(BAD);
  return "Porównanie geometrii statycznych scen GLB: "+ProjectAudit052.label(a)+" → "+ProjectAudit052.label(b)+".\n"
    +"Rozmiar pliku: "+x.bytes+" → "+y.bytes+" B ("+change(x.bytes,y.bytes)+").\n"
    +"Trójkąty w instancjach (TRIANGLES): "+x.triangles+" → "+y.triangles+" ("+change(x.triangles,y.triangles)+").\n"
    +"Instancje siatek: "+x.instances+" → "+y.instances+"; prymitywy: "+x.primitives+" → "+y.primitives+"; używane pozycje: "+x.positions+" → "+y.positions+".\n"
    +"Wymiary XYZ: "+GlbScene060.fmt(x.dims)+" → "+GlbScene060.fmt(y.dims)+" m.\n"
    +"Minimum XYZ: "+GlbScene060.fmt(x.lo)+" → "+GlbScene060.fmt(y.lo)+" m; maksimum XYZ: "+GlbScene060.fmt(x.hi)+" → "+GlbScene060.fmt(y.hi)+" m.\n"
    +"Rzeczywiste pozycje i zakresy indeksów BIN w domyślnej scenie, bez renderowania. Nie oceniam wyglądu, jakości topologii, pamięci GPU ani FPS; oba oryginały bez zmian.";
 }
}
