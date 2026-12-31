package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;

/** Explicit save of immediately completed exact multi-read plan, not private results. */
final class LearnRoutine067 {
 static final String BAD="Nie zapamiętałem planu. Bezpośrednio wcześniej musi być kompletny plan co najmniej dwóch lokalnych odczytów w tym samym projekcie, a jego wyniki nadal muszą się zgadzać.";
 static String request(String text){
  if(text==null||text.length()>160)return null;
  Matcher m=Pattern.compile("(?iu)(?:zapamiętaj|zapamietaj|zapisz) (?:ten|ostatni) plan jako\\s+(.{1,40})").matcher(text.trim().replaceAll("[.!?]+$",""));
  return m.matches()?ProjectRoutines065.name(m.group(1)):null;
 }
 static void need(boolean yes)throws IOException{if(!yes)throw new IOException(BAD);}
 static ReadonlyBatch065.Plan eligible(List<String> rows){
  try{ReadonlyBatch065.Plan p=ProjectRoutines065.checkPlan(rows);for(ReadonlyBatch065.Step s:p.steps)if(s.kind.equals("everyday")||s.kind.equals("hash")&&s.args[1]!=null)return null;return p;}catch(Exception e){return null;}
 }
 static final class Observed { final String answer;final JSONArray hashes;Observed(String a,JSONArray h){answer=a;hashes=h;}}
 static Observed observe(List<String> rows,ReadonlyBatch065.Reader reader)throws Exception{
  ReadonlyBatch065.Plan p=eligible(rows);need(p!=null);
  List<RoutineBaseline065.Observation> out=RoutineBaseline065.observe(p,reader);
  StringBuilder a=new StringBuilder("Wyniki planu lokalnych odczytów:");JSONArray hashes=new JSONArray();boolean complete=out.size()==rows.size();
  for(RoutineBaseline065.Observation o:out){a.append("\n").append(o.index).append(". ").append(o.result==null?ReadonlyBatch065.FAIL:o.result);if(o.sha==null)complete=false;else hashes.put(o.sha);}
  return new Observed(a.append(RoutineBaseline065.SUFFIX).toString(),complete?hashes:null);
 }
 static JSONObject evidence(List<String> rows,JSONArray hashes)throws Exception{
  if(hashes==null)return null;JSONArray steps=new JSONArray(rows);
  return new JSONObject().put("steps",steps).put("hashes",hashes).put("definition",ExampleMemory059.digest(steps.toString()));
 }
 static final class Learned {final String answer,updated;Learned(String a,String u){answer=a;updated=u;}}
 static Learned learn(String raw,String project,String name,JSONObject prior,ReadonlyBatch065.Reader reader)throws Exception{
  need(prior!=null&&"project_read".equals(prior.optString("kind"))&&project.equals(prior.optString("project"))&&ProjectRoutines065.valid(name));
  JSONObject proof=prior.optJSONObject("learn_routine067");need(proof!=null&&proof.length()==3);
  JSONArray steps=proof.getJSONArray("steps"),hashes=proof.getJSONArray("hashes");
  List<String> rows=ProjectRoutines065.strings(steps);need(hashes.length()==rows.size()&&ExampleMemory059.digest(steps.toString()).equals(proof.optString("definition"))&&eligible(rows)!=null);
  for(int i=0;i<hashes.length();i++)need(hashes.get(i) instanceof String&&hashes.getString(i).matches("[a-f0-9]{64}"));
  ProjectRoutines065.Result r=ProjectRoutines065.apply(raw,project,new ProjectRoutines065.Command("save",name,rows));
  if(r.updated==null)return new Learned(r.answer,null);
  Observed live=observe(rows,reader);need(live.hashes!=null&&live.hashes.toString().equals(hashes.toString()));
  return new Learned("Zapamiętałem sprawdzony plan jako rutynę "+name+": "+rows.size()+" kompletnych odczytów. W przyszłości napisz „Uruchom rutynę "+name+"”. Nie zapisuję wyników w rutynie; odczyt wykona się tylko na polecenie.",r.updated);
 }
}
