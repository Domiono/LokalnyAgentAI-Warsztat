package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Replay one selected step, reconstructed from exact recent user plan, not assistant text. */
final class PlanStep067 {
 static final String KIND="plan_step067",MISSING="Nie mam potwierdzonego planu w bieżącym kontekście i projekcie. Najpierw wykonaj plan lokalnych odczytów.",HOLD="Wskaż jeden krok planu, np. „Powtórz krok 2”. Nie wykonuję dodatkowych działań.";
 static final String NUM="[1-6]|pierwszy|drugi|trzeci|czwarty|piaty|szosty";
 static final String LEAD="(?:(?:a teraz|teraz|prosze) )?(?:powtorz|sprawdz ponownie|przelicz ponownie|porownaj ponownie|porownaj z poprzednim wynikiem) ";
 static final Pattern EXACT=Pattern.compile("^"+LEAD+"(?:(?:krok|punkt) ("+NUM+")|("+NUM+") (?:krok|punkt))$");
 static final Pattern BAD=Pattern.compile("^"+LEAD+"(?:krok|punkt|pierwszy krok|drugi krok|trzeci krok|czwarty krok|piaty krok|szosty krok)\\b");
 static Integer request(String text){
  if(text==null||text.length()>300)return null;
  String t=NaturalChat.fold(text).replaceAll("^[ .!?]+|[ .!?]+$","").replaceAll("\\s+"," ");Matcher m=EXACT.matcher(t);
  if(m.matches()){String n=m.group(1)==null?m.group(2):m.group(1);return n.matches("[1-6]")?Integer.parseInt(n):Arrays.asList("pierwszy","drugi","trzeci","czwarty","piaty","szosty").indexOf(n)+1;}
  return BAD.matcher(t).lookingAt()?0:null;
 }
 static JSONObject anchor(String project,String source,List<String> reports)throws Exception{
  JSONArray values=new JSONArray();for(String r:reports)values.put(TextWorkshop065.digest(r));
  return new JSONObject().put("kind","project_read").put("plan_step067",true).put("project",project).put("source",TextWorkshop065.digest(source)).put("reports",values);
 }
 static NaturalReadPlan066.Plan previous(JSONArray history,JSONObject a,String project)throws Exception{
  if(a==null||!"project_read".equals(a.optString("kind"))||!a.optBoolean("plan_step067")||!project.equals(a.optString("project")))return null;
  JSONArray hashes=a.optJSONArray("reports");if(hashes==null||hashes.length()<2||hashes.length()>6)return null;
  for(int j=0;j<hashes.length();j++)if(!hashes.optString(j).matches("[a-f0-9]{64}"))return null;
  for(int i=history.length()-1;i>=Math.max(0,history.length()-40);i--){JSONObject row=history.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset"))break;
   if("user".equals(row.optString("role"))&&TextWorkshop065.digest(row.optString("content")).equals(a.optString("source"))){
    NaturalReadPlan066.Plan p=NaturalReadPlan066.prepare(NaturalReadPlan066.request(row.optString("content")));return p.error==null&&p.steps.size()==hashes.length()?p:null;
   }
  }return null;
 }
 static String answer(int index,String report,JSONObject a)throws Exception{
  if(report.contains(ReadonlyBatch065.FAIL))return "Krok "+index+": "+report;
  boolean same=TextWorkshop065.digest(report).equals(a.getJSONArray("reports").getString(index-1));
  return "Powtarzam tylko krok "+index+".\n"+report+"\n"+(same?"Wynik jest identyczny z zapisanym wynikiem tego kroku.":"Wynik różni się od zapisanego wyniku tego kroku.")+"\nNie porównywałem całej treści pliku; nie zmieniam plików.";
 }
}
