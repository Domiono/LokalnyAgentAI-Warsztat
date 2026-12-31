package pl.localagent.ai;
import java.util.*;
import org.json.*;
final class StartupProgress063 {
 static final String HOLD="Nie potwierdziłem postępu planu startu Godot. Sprawdź wybrany projekt.",PLAIN="Przywróć brakujący zasób startowy: ",UID="Sprawdź UID i przywróć odwołanie: ";
 static String request(String t){
  String s=NaturalChat.fold(t).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  if(Arrays.asList("sprawdz postep naprawy startu godot","czy naprawa startu godot jest skonczona").contains(s))return "review";
  if(Arrays.asList("oznacz przywrocone zasoby startowe godot","zaktualizuj plan naprawy startu godot").contains(s))return "mark";
  return null;
 }
 static ProjectTasks062.Result prepare(String raw,String key,GodotStartup062.Details details,String mode){
  try{
   if(!key.matches("[a-f0-9]{64}")||!Arrays.asList("review","mark").contains(mode))return new ProjectTasks062.Result(null,HOLD);
   JSONObject d=ProjectTasks062.load(raw),block=d.optJSONObject(key);JSONArray rows=block==null?new JSONArray():block.getJSONArray("rows");
   Set<String> missing=new HashSet<>(details.paths);int[] counts=new int[4];int changed=0;StringBuilder lines=new StringBuilder();
   for(int i=0;i<rows.length();i++){
    JSONArray row=rows.getJSONArray(i);String label=row.getString(1),prefix=label.startsWith(PLAIN)?PLAIN:label.startsWith(UID)?UID:null;
    if(prefix==null)continue;String path=label.substring(prefix.length());if(!path.matches("[A-Za-z0-9_./-]{1,160}"))continue;
    int status=missing.contains(path)?1:prefix.equals(PLAIN)&&details.present.contains(path)?0:2;
    counts[status]++;if(mode.equals("mark")&&status==0&&!row.getBoolean(2)){row.put(2,true);changed++;}
    if(status==1&&row.getBoolean(2))counts[3]++;
    lines.append("\n• ").append(row.getInt(0)).append(". ").append(path).append(": ").append(status==0?"ścieżka obecna i osiągalna":status==1?"nadal brak":"niepotwierdzony (np. brak odwołania lub UID)").append("; ").append(row.getBoolean(2)?"zrobione":"otwarte");
   }
   String msg="Postęp planu startu Godot: obecne "+counts[0]+", nadal brak "+counts[1]+", niepotwierdzone "+counts[2]+"; nowe oznaczenia "+changed+".";
   if(lines.length()==0)msg+=" Brak zapisanych zadań tego planu.";
   msg+=lines;
   if(counts[3]>0)msg+="\nUwaga: "+counts[3]+" zad. oznaczone jako zrobione nadal ma brakującą ścieżkę.";
   if(details.partial)msg+="\nAudyt częściowy; nie wszystkie zależności można potwierdzić.";
   msg+="\nPotwierdzam tylko obecność osiągalnej ścieżki, nie poprawność zasobu ani działanie gry. Pozostałe statusy bez zmian; plików nie zmieniłem.";
   return new ProjectTasks062.Result(changed>0?d.toString():null,msg);
  }catch(Exception e){return new ProjectTasks062.Result(null,HOLD);}
 }
}
