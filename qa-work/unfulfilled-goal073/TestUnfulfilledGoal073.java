package pl.localagent.ai;
import java.nio.file.*;
import org.json.*;
public final class TestUnfulfilledGoal073{
 static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);}
 static JSONArray history(String goal,JSONObject anchor)throws Exception{return new JSONArray().put(new JSONObject().put("role","user").put("content",goal)).put(new JSONObject().put("role","assistant").put("content",UnfulfilledGoal073.NOTICE).put("anchor",anchor));}
 static void append(JSONArray h,String follow,UnfulfilledGoal073.Resolved r)throws Exception{h.put(new JSONObject().put("role","user").put("content",follow)).put(new JSONObject().put("role","assistant").put("content",r.text).put("anchor",r.anchor));}
 public static void main(String[] args)throws Exception{
  String goal="zrób model 3d nabrzeża",project="synthetic-owner";
  JSONObject anchor=UnfulfilledGoal073.mark(project,goal,null,0);
  JSONArray h=history(goal,anchor);
  JSONArray cases=new JSONArray(Files.readString(Path.of(args[0])));
  for(int i=0;i<cases.length();i++){
   JSONObject c=cases.getJSONObject(i);String t=c.getString("text");
   check(UnfulfilledGoal073.quotedAntecedent(anchor,t)==c.getBoolean("quote"),t+" quote");
   check(UnfulfilledGoal073.continuation(t)==c.getBoolean("continuation"),t+" continuation");
  }
  UnfulfilledGoal073.Resolved r=UnfulfilledGoal073.resolve(h,project,"dopracuj");
  check(r!=null&&r.text.contains(goal),"initial exact goal");
  append(h,"dopracuj",r);h=new JSONArray(h.toString());
  r=UnfulfilledGoal073.resolve(h,project,"kontynuuj");check(r!=null&&r.text.contains(goal),"restart/chain");
  check(UnfulfilledGoal073.resolve(h,"foreign","dopracuj").text.equals(UnfulfilledGoal073.MISSING),"foreign");
  check(UnfulfilledGoal073.resolve(new JSONArray(),project,"dopracuj").text.equals(UnfulfilledGoal073.MISSING),"clear");
  check(UnfulfilledGoal073.resolve(h,project,"zrób nowy model 3D")==null,"explicit new");
  JSONArray tamper=history("zrób model 3d innego obiektu",anchor);
  check(UnfulfilledGoal073.resolve(tamper,project,"dopracuj").text.equals(UnfulfilledGoal073.MISSING),"tampered original");
  JSONArray reset=history(goal,anchor);reset.getJSONObject(0).put("context_reset",true);
  check(UnfulfilledGoal073.resolve(reset,project,"dopracuj").text.equals(UnfulfilledGoal073.MISSING),"reset");
  JSONArray gap=history(goal,UnfulfilledGoal073.mark(project,goal,"0".repeat(64),2));
  check(UnfulfilledGoal073.resolve(gap,project,"dopracuj").text.equals(UnfulfilledGoal073.MISSING),"broken depth");
  check(ConversationFailure070.unresolvedReference("dopracuj"),"existing interrupted hold");
  JSONArray explain=history(goal,anchor);
  String question="co to znaczy \"dalszego dopracowania\" ?";
  UnfulfilledGoal073.Resolved explanation=UnfulfilledGoal073.resolve(explain,project,question);
  check(explanation!=null&&explanation.text.contains("dodatkowego modelowania")&&explanation.text.contains(goal),"legacy explanation");
  append(explain,question,explanation);check(UnfulfilledGoal073.resolve(explain,project,"dopracuj").text.contains(goal),"retain after explain");
  explain.getJSONObject(explain.length()-1).put("content","fałszywa odpowiedź");
  check(UnfulfilledGoal073.resolve(explain,project,"dopracuj").text.equals(UnfulfilledGoal073.MISSING),"forged reply");
  System.out.println("PASS "+cases.length()+" fresh quote/continuation parity + 12 exact chain/restart/foreign/clear/tamper/reset/depth/new/interrupted");
 }
}
