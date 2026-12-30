package pl.localagent.ai;
import java.text.Normalizer;
import java.util.*;
/** Metadata-only bounded storage audit. */
final class ProjectSizes054{
 static boolean requested(String text){
  String t=Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceFirst("(?<![ ?!.])[ ?!.]+$","");
  return t.matches("(?:(?:pokaz|znajdz|sprawdz|wymien) (?:mi )?(?:najwieksze|najciezsze) pliki (?:w projekcie|projektu)|ktore pliki (?:w projekcie|projektu) sa najwieksze|ile miejsca zajmuja pliki projektu)");
 }
 static boolean asset(String path){return path.toLowerCase(Locale.ROOT).matches(".*\\.(godot|tscn|tres|glb|gltf|blend|fbx|obj|png|jpg|jpeg|webp|wav|ogg|mp3)");}
 static final class Entry{final String path;final long size;Entry(String p,long s){path=p;size=s;}}
 static final class Scan{final List<Entry> known=new ArrayList<>();int dirs,entries,unknown;boolean limited;
  int count(){return known.size()+unknown;}
  void add(String p,long size){if(size<0)unknown++;else known.add(new Entry(p,size));}
 }
 static String report(Scan s){
  s.known.sort((a,b)->{int cmp=Long.compare(b.size,a.size);return cmp!=0?cmp:a.path.compareTo(b.path);});
  java.math.BigInteger sum=java.math.BigInteger.ZERO;for(Entry e:s.known)sum=sum.add(java.math.BigInteger.valueOf(e.size));
  StringBuilder b=new StringBuilder("Rozmiary na dysku: "+s.known.size()+" plików, razem "+sum+" B; nieznany rozmiar: "+s.unknown+".");
  for(int i=0;i<Math.min(5,s.known.size());i++){Entry e=s.known.get(i);b.append("\n• ").append(ProjectAudit052.label(e.path)).append(" — ").append(e.size).append(" B");}
  if(s.limited||s.unknown>0)b.append("\nWynik ograniczony do dostępnej części projektu.");
  return b.append("\nMetadane plików, nie zużycie RAM ani VRAM. Nie czytałem zawartości ani nie zmieniałem projektu.").toString();
 }
}
