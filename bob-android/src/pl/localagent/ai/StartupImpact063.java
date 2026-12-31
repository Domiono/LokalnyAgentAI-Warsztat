package pl.localagent.ai;
import java.util.*;
import org.json.*;
final class StartupImpact063{
 static final String BAD="Nie potwierdziłem wpływu zmian na start Godot. Sprawdź projekt i zapisany punkt kontrolny.";
 static boolean request(String t){return Arrays.asList("ktore zmiany kodu wplywaja na start godot","sprawdz wplyw zmian kodu na start godot").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));}
 static String report(String raw,String key,JSONObject now,GodotStartup062.Details detail){
  try{
   if(!key.matches("[a-f0-9]{64}"))return BAD;
   JSONObject stored=ProjectCheckpoint062.load(raw),old=stored.optJSONObject(key);
   if(old==null)return ProjectCheckpoint062.MISSING;
   Set<String> added=ProjectCheckpoint062.keys(now),removed=ProjectCheckpoint062.keys(old),changed=new TreeSet<>();
   added.removeAll(ProjectCheckpoint062.keys(old));removed.removeAll(ProjectCheckpoint062.keys(now));
   for(String p:ProjectCheckpoint062.keys(now))if(old.has(p)&&!old.getString(p).equals(now.getString(p)))changed.add(p);
   Set<String> affected=new TreeSet<>(added);affected.addAll(changed);affected.retainAll(detail.present);
   Set<String> broken=new TreeSet<>(removed);broken.retainAll(detail.paths);
   Set<String> unknown=new TreeSet<>(added);unknown.addAll(removed);unknown.addAll(changed);unknown.removeAll(affected);unknown.removeAll(broken);
   StringBuilder b=new StringBuilder("Wpływ zmian kodu na start Godot: osiągalne dodane/zmienione "+affected.size()+", usunięte z brakującym odwołaniem "+broken.size()+", pozostałe niepotwierdzone "+unknown.size()+".");
   String[] names={"Sprawdź po zmianie","Przywróć lub popraw odwołanie","Niepotwierdzony wpływ"};
   List<Set<String>> rows=Arrays.asList(affected,broken,unknown);
   for(int i=0;i<rows.size();i++){List<String> vals=new ArrayList<>(rows.get(i));if(vals.isEmpty())continue;b.append("\n").append(names[i]).append(": ").append(String.join(", ",vals.subList(0,Math.min(10,vals.size())))).append(vals.size()>10?" (+ kolejne)":"");}
   if(detail.partial)b.append("\nAnaliza zależności częściowa.");
   return b.append("\nTo priorytet testów na podstawie bieżących jawnych zależności i sum kodu, nie dowód przyczyny. Nie sprawdza zmian scen, tekstur ani zależności dynamicznych. Punkt kontrolny i pliki bez zmian, niczego nie uruchomiłem.").toString();
  }catch(Exception e){return BAD;}
 }
}
