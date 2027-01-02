package pl.localagent.ai;
import org.json.JSONArray;
/** Read-only verified discussion context; never instructions to the geometry worker. */
final class SpatialContext079 {
 final String goal,label;
 private SpatialContext079(String g,String l){goal=g;label=l;}
 static SpatialContext079 read(JSONArray history,String project)throws Exception{
  UnfulfilledGoal073.Bound b=UnfulfilledGoal073.verifiedContext(history,project);
  if(b==null||!UnfulfilledGoal073.NEEDS.equals(b.state))return new SpatialContext079("Ręcznie zdefiniowany zestaw części","Nie mam potwierdzonego celu z rozmowy. Zestaw niezależny, parametry dobierasz ręcznie.");
  StringBuilder label=new StringBuilder("Cel z rozmowy: „").append(b.goal).append("”.");
  if(!b.confirmed.isEmpty()){label.append(" Potwierdzone nawiązania: ");for(int i=0;i<b.confirmed.size();i++){if(i>0)label.append("; ");label.append("„").append(b.confirmed.get(i)).append("”");}label.append(".");}
  label.append(" Parametry dobierasz ręcznie; nie zostały automatycznie odczytane ani zastosowane.");
  return new SpatialContext079(b.goal,label.toString());
 }
}
