package pl.localagent.ai;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.util.*;
import android.content.SharedPreferences;
import org.json.*;
/** Existing NaturalReadPlan066 re-used on the existing worker. Local only. */
final class GoalReadRunner068{
 interface Scope {boolean valid()throws Exception;}
 static final class PrefStore implements GoalRunner068.Store{
  final SharedPreferences prefs;PrefStore(SharedPreferences p){prefs=p;}
  public String load(){return prefs.getString(GoalRunner068.KEY,null);}
  public void save(String value)throws IOException{if(!prefs.edit().putString(GoalRunner068.KEY,value).commit())throw new IOException("Checkpoint niezapisany");}
  public void clear()throws IOException{if(!prefs.edit().remove(GoalRunner068.KEY).commit())throw new IOException("Checkpoint nie został usunięty");}
 }
 static String sourceHash(String text)throws Exception{return ArtifactPhoto.sha(text.getBytes(StandardCharsets.UTF_8));}
 static JSONArray descriptors(NaturalReadPlan066.Plan p)throws Exception{
  JSONArray out=new JSONArray();int i=0;
  for(NaturalReadPlan066.Step step:p.steps){JSONArray ops=new JSONArray();for(NaturalReadPlan066.Read op:step.ops){JSONArray args=new JSONArray();for(String a:op.args)args.put(a==null?JSONObject.NULL:a);ops.put(new JSONArray().put(op.kind).put(args));}
   out.put(new JSONObject().put("id","s"+(++i)).put("tool","local_preflighted_read").put("effect","local_read").put("args",new JSONObject().put("operations",ops).put("answer_sha",step.answer==null?JSONObject.NULL:GoalContract068.digest(step.answer))));
  }return out;
 }
 static JSONObject plan(String text,String project,NaturalReadPlan066.Plan p)throws Exception{
  if(p==null||p.error!=null||p.steps==null)throw new IOException("Niepotwierdzony plan");return GoalContract068.build(sourceHash(text),project,descriptors(p),"none",6);
 }
 static boolean safeReport(String r){return r!=null&&!r.isEmpty()&&r.length()<=1000&&!PersonalMemory.sensitive(r)&&ProjectReadPolicy.scrub(r).equals(r)&&!r.contains(ReadonlyBatch065.FAIL)&&!NaturalChat.fold(r).matches("(?s).*(wynik[^.\\n]{0,80}niepotwierdzon|wynik czesciowy|niepotwierdzone wymiary).*");}
 static boolean verifySaved(JSONObject step,JSONObject result,Scope scope)throws Exception{
  if(!scope.valid()||!GoalContract068.validResult(step,result)||!safeReport(result.getString("message")))return false;
  JSONObject e=result.getJSONObject("evidence");return e.length()==2&&GoalContract068.digest(result.getString("message")).equals(e.optString("report_sha"))&&GoalContract068.digest(step).equals(e.optString("step_sha"));
 }
 static JSONObject run(String text,String project,NaturalReadPlan066.Plan p,GoalRunner068.Store store,ReadonlyBatch065.Reader reader,Scope scope,boolean resume,GoalRunner068.Cancel cancelled,GoalRunner068.Progress progress,long budget,GoalRunner068.Clock clock)throws Exception{
  if(!scope.valid())throw new IOException("Projekt zmienił się");JSONObject plan=plan(text,project,p);JSONArray specs=plan.getJSONArray("steps");Map<String,JSONObject> observed=new HashMap<>();
  return GoalRunner068.run(plan,store,step->{
   int index=Integer.parseInt(step.getString("id").substring(1))-1;if(index<0||index>=p.steps.size()||!GoalContract068.canonical(step).equals(GoalContract068.canonical(specs.getJSONObject(index)))||!scope.valid())throw new IOException("Scope changed");
   String message=NaturalReadPlan066.report(p.steps.get(index),reader);
   if(!safeReport(message))return GoalContract068.stepResult(step,"inconclusive",new JSONObject(),"Odczyt nie został w pełni potwierdzony.");
   JSONObject result=GoalContract068.stepResult(step,"verified",new JSONObject().put("report_sha",GoalContract068.digest(message)).put("step_sha",GoalContract068.digest(step)),message);observed.put(step.getString("id"),result);return result;
  },(step,result)->observed.containsKey(step.optString("id"))&&GoalContract068.canonical(observed.get(step.optString("id"))).equals(GoalContract068.canonical(result))&&verifySaved(step,result,scope),GoalContract068::validPlan,GoalContract068::validResult,(step,result)->verifySaved(step,result,scope),resume,cancelled,progress,budget,clock);
 }
 static String recover(JSONArray history,String project,GoalRunner068.Store store)throws Exception{
  JSONObject saved=GoalRunner068.load(store);if(saved==null||!project.equals(saved.optString("project")))return null;
  for(int i=history.length()-1;i>=0&&i>=history.length()-40;i--){JSONObject msg=history.optJSONObject(i);if(msg==null||msg.optBoolean("context_reset"))break;if(!"user".equals(msg.optString("role")))continue;String text=msg.optString("content");if(!sourceHash(text).equals(saved.optString("goal_sha")))continue;
   NaturalReadPlan066.Plan p=NaturalReadPlan066.prepare(NaturalReadPlan066.request(text));if(p.error==null&&plan(text,project,p).getString("plan_sha").equals(saved.optString("plan_sha")))return text;
  }return null;
 }
 static String render(JSONObject row)throws Exception{
  StringBuilder out=new StringBuilder("Wyniki kolejnych lokalnych odczytów:");JSONArray reports=row.getJSONArray("reports");for(int i=0;i<reports.length();i++)out.append("\n").append(i+1).append(". ").append(reports.getJSONObject(i).getJSONObject("result").getString("message"));
  if("done".equals(row.optString("phase")))out.append("\nKażdy krok ma osobny wynik. Nie uruchamiałem kodu ani sieci i nie zmieniałem plików.");else{String reason=row.optString("reason"),label=reason.equals("budget")?"Limit czasu tego etapu":reason.equals("cancelled")?"Przerwano na Twoje polecenie":reason.equals("unverified")?"Następny wynik nie został potwierdzony":reason.equals("attempt_limit")?"Osiągnięto limit prób":"Sesja została przerwana";out.append("\n").append(label).append(". Zapisano ").append(row.getInt("next")).append(" z ").append(row.getJSONArray("ids").length()).append(" potwierdzonych wyników. Poprzednie wyniki dotyczą czasu odczytu. Nie uruchomiłem kolejnych kroków automatycznie.");if(!reason.equals("attempt_limit"))out.append(" Możesz wznowić ten sam plan. Wcześniejsze potwierdzone kroki nie zostaną powtórzone.");}return out.toString();
 }
}
