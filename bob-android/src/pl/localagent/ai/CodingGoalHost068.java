package pl.localagent.ai;
import java.util.regex.*;
import org.json.*;
/** Natural goal adapter for existing programming/diagnosis routing, no command grammar. */
final class CodingGoalHost068{
 static final String PAUSED="Zatrzymałem analizę lokalnego celu. Nie zapisałem pliku ani nie zachowałem częściowej propozycji.";
 static final Pattern REPAIR=Pattern.compile("\\b(?:napraw\\w*|popraw\\w*|ogarnij|zaradz\\w*|usun blad|zrob z tym porzadek)\\b");
 static final Pattern ANALYZE=Pattern.compile("\\b(?:sprawdz\\w*|przeanalizuj\\w*|zdiagnozuj\\w*|znajdz przyczyn\\w*)\\b");
 static final Pattern READ_ONLY=Pattern.compile("\\b(?:nie zmieniaj|niczego nie zmieniaj|bez zmian|tylko sprawdz|tylko diagnoz\\w*|bez zapisu)\\b");
 static final Pattern EXTERNAL=Pattern.compile("\\b(?:github|internet|online|wyslij\\w*|opublikuj\\w*|uruchom\\w*|usun\\w*|skasuj\\w*|zainstaluj\\w*)\\b|https?://");
 static final Pattern NEGATED=Pattern.compile("\\b(?:bez internetu|lokalnie bez internetu|nie wysylaj\\w*|nie uruchamiaj\\w*|bez uruchamiania|bez wysylania)\\b");
 static Boolean authority(String goal,String tool){
  if(!("programming".equals(tool)||"diagnosis".equals(tool))||goal==null||goal.length()<1||goal.length()>1000||PersonalMemory.sensitive(goal)||!ProjectReadPolicy.scrub(goal).equals(goal))return null;
  String t=NaturalChat.fold(goal),clean=NEGATED.matcher(t).replaceAll(" ");
  if(EXTERNAL.matcher(clean.replace("usun blad","napraw")).find())return null;
  boolean repair=REPAIR.matcher(t).find();
  if(!repair&&!"diagnosis".equals(tool)&&!DiagnosisProtocol.symptom(goal)&&!ANALYZE.matcher(t).find())return null;
  return repair&&!READ_ONLY.matcher(t).find();
 }
 static JSONObject plan(String goalHash,String project,boolean allow)throws Exception{
  JSONArray steps=new JSONArray().put(new JSONObject().put("id","inspect").put("tool","coding_evidence").put("args",new JSONObject().put("candidate",allow)).put("effect",allow?"local_candidate":"local_read"));
  if(allow)steps.put(new JSONObject().put("id","review").put("tool","coding_review").put("args",new JSONObject()).put("effect","review_proposal"));
  return GoalContract068.build(goalHash,project,steps,"none",2);
 }
 static JSONObject inspectResult(JSONObject plan,CodingWorkflow068.Result r)throws Exception{
  JSONObject evidence=new JSONObject().put("candidate",r.next!=null).put("related_tests",r.evidenceCount);
  if(r.next!=null)evidence.put("path",r.path).put("candidate_sha",ExampleMemory059.digest(r.next));
  return GoalContract068.stepResult(plan.getJSONArray("steps").getJSONObject(0),r.next!=null?"verified":"inconclusive",evidence,r.answer.substring(0,Math.min(1800,r.answer.length())));
 }
 static JSONObject reviewResult(JSONObject plan,CodingWorkflow068.Result r)throws Exception{
  JSONObject evidence=new JSONObject().put("path",r.path).put("candidate_sha",ExampleMemory059.digest(r.next));
  return GoalContract068.stepResult(plan.getJSONArray("steps").getJSONObject(1),"awaiting_approval",evidence,"Przygotowałem zweryfikowaną propozycję do zatwierdzenia. Plik pozostał bez zmian.");
 }
}
