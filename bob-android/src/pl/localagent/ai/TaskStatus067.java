package pl.localagent.ai;
import java.util.*;
import org.json.*;
/** Natural progress reports from existing current state, no invented background work. */
final class TaskStatus067{
 static final String IDLE="Nie mam bieżącego zadania wykonywanego w tle w tej aplikacji.",NO_EVIDENCE="Nie mam też potwierdzonego wyniku ostatniej pracy. Podaj zadanie, którym mam się zająć.",WAIT="Nie uruchamiam kolejnych działań bez Twojego polecenia.";
 static final Set<String> REQUESTS=new HashSet<>(Arrays.asList("jak idzie","jak idzie praca","jak idzie zadanie","i jak","i jak idzie","i jak postepy","jak postepy","jakie postepy","na czym stoimy","na jakim etapie jestes","co juz zrobiles","co do tej pory zrobiles","pracujesz","czy pracujesz","czy jeszcze pracujesz","status","jaki status"));
 static boolean request(String t){return t!=null&&t.length()<=160&&REQUESTS.contains(NaturalChat.fold(t).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$",""));}
 /** The Activity supplies its live owner and actual pending snapshot. No tool authority. */
 static UnfulfilledGoal073.Resolved preserveUnmetIdle(JSONArray history,String project,String text,PendingControl066.Snapshot s,boolean peerClear)throws Exception{
  if(!peerClear||!request(text)||!UnfulfilledGoal073.safe(text)||s==null||!s.entries.isEmpty()||s.running||s.dormant)return null;
  UnfulfilledGoal073.Bound b=UnfulfilledGoal073.verifiedGoal(history,project);
  if(b==null||!UnfulfilledGoal073.NEEDS.equals(b.state)||b.depth>=4)return null;
  return new UnfulfilledGoal073.Resolved(UnfulfilledGoal073.statusResponse(b.goal),UnfulfilledGoal073.mark(project,text,b.root,b.depth+1,UnfulfilledGoal073.STATUS));
 }
 static JSONObject keepRead(JSONArray h,JSONObject a,String project)throws Exception{
  JSONObject keep=new JSONObject(a.toString());JSONObject m=MeasurementFollow067.previous(h,a,project);
  if(m!=null)return MeasurementFollow067.add(keep,m);
  if(!keep.has("readonly_follow065")){
   JSONObject before=h.optJSONObject(h.length()-2),last=h.optJSONObject(h.length()-1);
   if(last!=null&&before!=null&&!last.optBoolean("context_reset")&&!before.optBoolean("context_reset")&&"assistant".equals(last.optString("role"))&&"user".equals(before.optString("role"))&&ReadonlyFollow065.parse(before.optString("content"))!=null)keep.put("readonly_follow065",before.optString("content"));
  }return keep;
 }
 static ResultScope065.Result preliminary(JSONArray h,JSONObject a,String project)throws Exception{
  String k=a==null?"":a.optString("kind");
  if(k.equals("project_read")&&project!=null&&project.equals(a.optString("project"))){
   if(a.optBoolean("file_health_choice067"))return new ResultScope065.Result("Czekam na wybór jednego pliku z poprzednio pokazanej listy. Nie odczytałem jeszcze jego treści.",a);
   JSONArray reports=a.optJSONArray("reports");if(a.optBoolean("plan_step067")&&reports!=null&&reports.length()>=2&&reports.length()<=6)return new ResultScope065.Result("W rozmowie zapisano wyniki "+reports.length()+" kroków lokalnego planu; sprawdź każdy osobny wynik. Mogę powtórzyć wskazany krok.",a);
   return new ResultScope065.Result("Ostatni wynik lokalnego narzędzia jest zapisany w rozmowie. Nie powtarzam odczytu bez polecenia ani nie zakładam, że cały plik działa.",keepRead(h,a,project));
  }
  if(Arrays.asList("creative_choice066","artifact_intent065").contains(k))return new ResultScope065.Result("Czekam na Twój wybór zakresu poprzedniego zadania. Nie uruchamiam go przed wyborem.",a);
  if(k.equals("material"))return new ResultScope065.Result("Ostatni wynik materiału PBR jest w rozmowie. Nie potwierdzam teraz integralności map; możesz poprosić o sprawdzenie zapisanych map.",a);
  if(k.equals("calc065"))return new ResultScope065.Result("Ostatnie obliczenie jest w rozmowie. Możesz kontynuować działania na jego wyniku.",a);
  if(Arrays.asList("writing","text_repair065").contains(k)){TextWorkshop065.Draft d=TextWorkshop065.current(h,a);if(d!=null)return new ResultScope065.Result("Ostatni tekst jest zachowany. Możesz kontynuować redakcję lub wrócić do ostatniego tekstu.",TextWorkshop065.repairAnchor(d));}
  return null;
 }
 static ResultScope065.Result finish(ResultScope065.Result r,PendingControl066.Snapshot s)throws Exception{
  if(r==null||r.answer.equals(ResultScope065.UNKNOWN))r=new ResultScope065.Result(NO_EVIDENCE,null);
  if(s==null)return new ResultScope065.Result("Nie potwierdziłem stanu zadań. Nie uruchamiam żadnego nowego działania.",null);
  if(!s.entries.isEmpty()||s.running||s.dormant)return new ResultScope065.Result(s.report()+"\n"+(r.keep!=null?r.answer:WAIT),new JSONObject((r.keep!=null?r.keep:s.anchor()).toString()).put("status_only067",true));
  return new ResultScope065.Result(IDLE+"\n"+r.answer,r.keep==null?null:new JSONObject(r.keep.toString()).put("status_only067",true));
 }
}
