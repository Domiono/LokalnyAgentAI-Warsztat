package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class GlbTextureCompare061 {
 static final String BAD="Nie potwierdziłem pełnego porównania tekstur GLB. Wymagane dwa różne lokalne GLB z osadzonymi, obsługiwanymi nagłówkami PNG/JPEG, bez pominiętych obrazów.";
 static String[] request(String text){Matcher m=Pattern.compile("(?iu)(?:porównaj|porownaj|zestaw)\\s+(?:pamięć|pamiec|budżet|budzet)\\s+tekstur\\s+GLB\\s+([A-Za-z0-9_./-]{1,160}\\.glb)\\s+(?:i|oraz|z)\\s+([A-Za-z0-9_./-]{1,160}\\.glb)[?!]?").matcher(text.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static String change(long a,long b){if(a==b)return "bez zmian";if(a==0)return "bez podstawy procentowej";return String.format(Locale.ROOT,"%+.1f%%",100.0*(b-a)/a).replace('.',',');}
 static String report(String a,String b,GlbTexture058.Metrics x,GlbTexture058.Metrics y)throws IOException {
  if(x.skipped!=0||y.skipped!=0)throw new IOException(BAD);
  return "Porównanie budżetu tekstur GLB: "+ProjectReadPolicy.scrub(a)+" → "+ProjectReadPolicy.scrub(b)+".\nUnikalne osadzone zakresy obrazów: "+x.checked+" → "+y.checked+"; powielone: "+x.duplicates+" → "+y.duplicates+".\nRGBA8: "+x.total+" → "+y.total+" B ("+change(x.total,y.total)+").\nZ pełnymi mipmapami: "+x.mips+" → "+y.mips+" B ("+change(x.mips,y.mips)+").\nSzacunek z nagłówków PNG/JPEG, nie rzeczywista pamięć GPU ani FPS. Nie oceniam wyglądu lub jakości tekstur, nie pobieram URI i nie zmieniam plików.";
 }
}
