package pl.localagent.ai;
import java.util.*;
import org.json.*;
final class StartupPlan062 {
 static final String HOLD="Nie zapisałem planu naprawy. Sprawdź folder projektu, pojemność listy i poprawność ścieżek.";
 static boolean request(String t){return Arrays.asList("zapisz plan naprawy startu godot","zaplanuj naprawe startu godot","dodaj zadania naprawy startu godot").contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));}
 static ProjectTasks062.Result prepare(String raw,String key,GodotStartup062.Details details){
  try{
   JSONObject data=ProjectTasks062.load(raw),block=data.optJSONObject(key);List<String> labels=new ArrayList<>();int omitted=0;
   for(int i=0;i<details.paths.size();i++){String path=details.paths.get(i),label=(details.uid.get(i)?"Sprawdź UID i przywróć odwołanie: ":"Przywróć brakujący zasób startowy: ")+path;
    if(labels.size()>=10||!path.matches("[A-Za-z0-9_./-]{1,160}")||!ProjectTasks062.valid(label)){omitted++;continue;}labels.add(label);}
   Set<String> existing=new HashSet<>();if(block!=null){JSONArray rows=block.getJSONArray("rows");for(int i=0;i<rows.length();i++)existing.add(rows.getJSONArray(i).getString(1).toLowerCase(Locale.ROOT));}
   String changed=raw;int added=0,repeat=0;
   for(String label:labels){String lower=label.toLowerCase(Locale.ROOT);if(existing.contains(lower)){repeat++;continue;}
    ProjectTasks062.Result r=ProjectTasks062.apply(changed,key,new ProjectTasks062.Command("add",label,0));if(r.raw==null)return new ProjectTasks062.Result(null,HOLD);changed=r.raw;added++;existing.add(lower);}
   String answer="Plan naprawy startu Godot: dodane zadania "+added+", już na liście "+repeat+", pominięte "+omitted+".";
   if(labels.isEmpty())answer+=" Nie mam odpowiednich potwierdzonych braków do zapisania.";
   if(details.partial||omitted>0)answer+=" Analiza niepełna; nie oznacza, że innych błędów nie ma.";
   answer+=" Wpisy istniejące zachowałem, także ich status. Pokaż zadania projektu, aby je przejrzeć. Pliki bez zmian; niczego nie uruchomiłem.";
   return new ProjectTasks062.Result(added>0?changed:null,answer);
  }catch(Exception e){return new ProjectTasks062.Result(null,HOLD);}
 }
}
