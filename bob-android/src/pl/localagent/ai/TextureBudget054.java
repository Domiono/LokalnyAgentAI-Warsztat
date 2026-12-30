package pl.localagent.ai;
import java.util.*;
/** Project-wide PNG header estimates, never decode actual pixels. */
final class TextureBudget054{
 static boolean requested(String text){return Arrays.asList("sprawdz budzet pamieci tekstur","pokaz najciezsze tekstury w pamieci","sprawdz pamiec tekstur w projekcie").contains(NaturalChat.fold(text).replaceFirst("(?<![ ?!.])[ ?!.]+$",""));}
 static final class Entry{String path;long x,y,bytes;Entry(String p,long w,long h){path=p;x=w;y=h;bytes=w*h*4;}}
 static final class Scan{List<Entry> known=new ArrayList<>();int dirs,entries,unknown;boolean limited;int count(){return known.size()+unknown;}}
 static String report(Scan s){
  s.known.sort((a,b)->{int cmp=Long.compare(b.bytes,a.bytes);return cmp!=0?cmp:a.path.compareTo(b.path);});long total=0;for(Entry e:s.known)total+=e.bytes;
  StringBuilder b=new StringBuilder("Szacunek tekstur PNG w RGBA8: "+s.known.size()+" nagłówków, razem "+total+" B ("+String.format(Locale.ROOT,"%.2f",total/1048576.0)+" MiB); niepotwierdzone: "+s.unknown+".");
  for(int i=0;i<Math.min(5,s.known.size());i++){Entry e=s.known.get(i);b.append("\n• ").append(ProjectAudit052.label(e.path)).append(" — ").append(e.x).append(" × ").append(e.y).append(", ").append(String.format(Locale.ROOT,"%.2f",e.bytes/1048576.0)).append(" MiB");}
  if(s.limited||s.unknown>0)b.append("\nWynik ograniczony do dostępnej części projektu.");
  return b.append("\nTo teoretyczny nieskompresowany rozmiar, nie faktyczne użycie RAM/VRAM ani mipmapy. Tylko nagłówki PNG z CRC, bez dekodowania i zmian.").toString();
 }
}
