package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Restore prior actual local tool output and its validated context, no execution. */
final class ReadResume067{
 static final String RESTORED="Przywrócony zapisany odczyt (bez ponownego otwierania pliku):\n",MISSING="Nie widzę potwierdzonego pasującego lokalnego odczytu w bieżącej rozmowie i projekcie.",PICK="Wybierz numer z właśnie pokazanej listy lokalnych odczytów. Nie powtarzam odczytu automatycznie.";
 static class Cmd{String mode,kind;int index;Cmd(String m,String k,int i){mode=m;kind=k;index=i;}}
 static class Entry{String key,kind,label,answer;JSONObject anchor;Entry(String k,String t,String l,String a,JSONObject e){key=k;kind=t;label=l;answer=a;anchor=e;}}
 static Cmd request(String text){
  if(text==null||text.length()>200)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  if(Arrays.asList("pokaz ostatnie lokalne odczyty","pokaz ostatnie odczyty","pokaz historie lokalnych odczytow","do jakich lokalnych odczytow mozemy wrocic").contains(t))return new Cmd("list",null,0);
  if(t.matches("(?:wroc|powroc) do (?:ostatniego|poprzedniego) (?:lokalnego )?(?:odczytu|sprawdzania pliku)"))return new Cmd("latest",null,0);
  if(t.matches("(?:wroc|powroc) do (?:ostatniego|poprzedniego) (?:lokalnego )?planu odczytow"))return new Cmd("latest","plan",0);
  if(t.matches("(?:wroc|powroc) do (?:ostatniego|poprzedniego) pomiaru(?: pliku)?"))return new Cmd("latest","measure",0);
  Matcher m=Pattern.compile("(?:wroc do|wybierz|przywroc) (?:odczytu|odczyt)(?: nr)? ([1-5])").matcher(t);return m.matches()?new Cmd("pick",null,Integer.parseInt(m.group(1))):null;
 }
 static boolean pathOk(String p){
  if(p==null||p.isEmpty()||p.length()>400||p.contains("\\")||p.contains(":")||PersonalMemory.sensitive(p)||!ProjectReadPolicy.scrub(p).equals(p))return false;
  for(int i=0;i<p.length();i++)if(p.charAt(i)<32||p.charAt(i)==127)return false;
  for(String part:p.split("/",-1)){String l=part.toLowerCase(Locale.ROOT);if(part.isEmpty()||part.startsWith(".")||Arrays.asList("node_modules","venv","__pycache__").contains(l)||l.matches(".*(?:secret|credential|password|token|private_key).*"))return false;}
  return true;
 }
 static Entry entry(String kind,String label,String answer,JSONObject a)throws Exception{return new Entry(TextWorkshop065.digest(answer+"\0"+a.toString()),kind,label,answer,a);}
 static Entry candidate(JSONArray h,String project,String answer,JSONObject a,String user)throws Exception{
  if(a==null||project==null||!project.equals(a.optString("project"))||answer==null||answer.isEmpty()||answer.length()>8000-RESTORED.length()||PersonalMemory.sensitive(answer)||!ProjectReadPolicy.scrub(answer).equals(answer))return null;
  if(a.optBoolean("status_only067")||answer.startsWith(RESTORED)||answer.startsWith(TaskStatus067.IDLE)||answer.startsWith(PendingControl066.STATUS)||answer.startsWith("Zachowano wynik narzędzia projektu.")||answer.startsWith("Potwierdzone teraz:"))return null;
  String k=a.optString("kind");
  if(k.equals("read_correction066")){
   if(MeasurementFollow067.sourceText(h,a.optString("source"))==null)return null;
   ReadCorrection066.Step p=ReadCorrection066.parse(a.optString("command"));if(p==null||p.ambiguous||p.ops.isEmpty())return null;
   String path=p.ops.get(0).args[0];for(NaturalReadPlan066.Read op:p.ops)if(!pathOk(op.args[0])||!path.equals(op.args[0]))return null;
   return entry("measure","Skorygowany odczyt pliku "+path,answer,a);
  }
  if(!k.equals("project_read")||a.optBoolean("file_health_choice067"))return null;
  if(a.optBoolean("plan_step067")){
   NaturalReadPlan066.Plan p=PlanStep067.previous(h,a,project);if(p==null||!answer.startsWith("Wyniki kolejnych lokalnych odczytów:"))return null;
   for(NaturalReadPlan066.Step step:p.steps)for(NaturalReadPlan066.Read op:step.ops)if(!pathOk(op.args[0]))return null;
   return entry("plan","Plan lokalnych odczytów ("+p.steps.size()+" kroków)",answer,a);
  }
  if(a.has("measurement_source067")){
   JSONObject marker=MeasurementFollow067.validatedMarker(h,a,project);if(marker==null)return null;
   ArtifactIntent065.Cmd origin=MeasurementFollow067.parseSource(MeasurementFollow067.sourceText(h,marker.optString("measurement_source067")));if(origin==null||!pathOk(origin.path))return null;
   ArrayList<String> labels=new ArrayList<>();for(String m:MeasurementFollow067.kinds(marker))labels.add(ArtifactIntent065.label(m));
   return entry("measure","Pomiar ("+String.join(", ",labels)+") — pierwotnie "+origin.path,answer,a);
  }
  String command=a.optString("readonly_follow065",user);ReadonlyFollow065.Step old=ReadonlyFollow065.parse(command);
  if(old!=null&&pathOk(old.args[0]))return entry("measure","Odczyt pliku "+old.args[0],answer,new JSONObject(a.toString()).put("readonly_follow065",command));
  ArtifactIntent065.Cmd p=MeasurementFollow067.parseSource(user);
  if(p!=null&&!p.ambiguous&&pathOk(p.path))return entry("measure","Pomiar pliku "+p.path,answer,MeasurementFollow067.add(new JSONObject(a.toString()),MeasurementFollow067.marker(TextWorkshop065.digest(user),p.kinds,"")));
  if("local_text059".equals(a.optString("scope"))&&ProjectContext059.valid(a)&&pathOk(a.optString("path")))return entry("text","Fragment "+a.optString("path")+", wiersze "+a.optInt("first")+"–"+a.optInt("last"),answer,a);
  return null;
 }
 static Entry completedGoal(JSONArray h,JSONObject a,GoalFlow068.Host host)throws Exception{
  if(host==null||a==null||!"project_read".equals(a.optString("kind"))||!Boolean.TRUE.equals(a.opt("goal_flow068"))||!"done".equals(a.optString("phase068")))return null;
  Object count=a.opt("step_count068"),verified=a.opt("verified_count068");if(!(count instanceof Integer)||!(verified instanceof Integer))return null;
  int n=(Integer)count;if(n<1||n>GoalFlow068.MAX_STEPS||!count.equals(verified))return null;
  GoalFlow068.Evidence e=GoalFlow068.savedEvidence(h,new GoalFlow068.Action(null,a),host);if(e==null||e.steps.size()!=n||e.reports.size()!=n)return null;
  LinkedHashSet<String> paths=new LinkedHashSet<>();StringBuilder text=new StringBuilder("Zachowane wyniki lokalnego planu: "+n+"/"+n+" odczytów. To dane z wcześniejszej kontroli, nie potwierdzenie obecnego stanu plików.");
  for(int i=0;i<n;i++){GoalFlow068.Step step=e.steps.get(i);if(!pathOk(step.path))return null;paths.add(step.path);text.append("\n").append(i+1).append(". ").append(step.path).append(" — ").append(ArtifactIntent065.label(step.kind)).append(" [historyczny odczyt]:\n").append(e.reports.get(i));}
  text.append("\n").append(GoalFlow068.GAP);String answer=text.toString();if(answer.length()>8000-RESTORED.length()||PersonalMemory.sensitive(answer)||!ProjectReadPolicy.scrub(answer).equals(answer))return null;
  JSONObject keep=new JSONObject().put("kind","local_chat_history").put("read_resume_goal078",a.getString("plan_sha068"));return entry("plan","Zapisany plan lokalny ("+n+" kroków): "+String.join(", ",paths),answer,keep);
 }
 static List<Entry> available(JSONArray h,String project){return available(h,project,null);}
 static List<Entry> available(JSONArray h,String project,GoalFlow068.Host host){
  List<Entry> rows=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(int i=h.length()-1;i>=Math.max(1,h.length()-40);i--){JSONObject row=h.optJSONObject(i),before=h.optJSONObject(i-1);if(row==null||before==null)continue;if(row.optBoolean("context_reset")||before.optBoolean("context_reset"))break;
   if(!"assistant".equals(row.optString("role"))||!"user".equals(before.optString("role")))continue;
   try{JSONObject anchor=row.optJSONObject("anchor");Entry e=anchor!=null&&Boolean.TRUE.equals(anchor.opt("goal_flow068"))?completedGoal(h,anchor,host!=null&&Objects.equals(project,host.project)?host:null):candidate(h,project,row.optString("content"),anchor,before.optString("content"));if(e!=null&&seen.add(e.key))rows.add(e);}catch(Exception ignored){}
  }return rows;
 }
 static TextWorkshop065.Result apply(JSONArray h,String project,Cmd c,JSONObject a)throws Exception{return apply(h,project,c,a,null);}
 static TextWorkshop065.Result apply(JSONArray h,String project,Cmd c,JSONObject a,GoalFlow068.Host host)throws Exception{
  List<Entry> rows=available(h,project,host);Entry selected=null;
  if(c.mode.equals("list")){
   if(rows.isEmpty())return new TextWorkshop065.Result(MISSING,null);
   JSONArray keys=new JSONArray();StringBuilder b=new StringBuilder("Zachowane lokalne odczyty (bez ponownego otwierania plików):");
   for(int i=0;i<Math.min(5,rows.size());i++){Entry e=rows.get(i);keys.put(e.key);b.append("\n").append(i+1).append(". ").append(e.label);}
   b.append("\nNapisz „Wróć do odczytu 1” lub podaj inny numer z listy.");
   return new TextWorkshop065.Result(b.toString(),new JSONObject().put("kind","local_chat_history").put("read_resume_choices067",keys));
  }
  if(c.mode.equals("pick")){
   JSONArray keys=a!=null&&"local_chat_history".equals(a.optString("kind"))?a.optJSONArray("read_resume_choices067"):null;
   if(keys==null||c.index<1||c.index>keys.length()||keys.length()>5)return new TextWorkshop065.Result(PICK,null);
   for(Entry e:rows)if(e.key.equals(keys.optString(c.index-1))){selected=e;break;}
  }else for(Entry e:rows)if(c.kind==null||c.kind.equals(e.kind)){selected=e;break;}
  return selected==null?new TextWorkshop065.Result(c.mode.equals("latest")?MISSING:PICK,null):new TextWorkshop065.Result(RESTORED+selected.answer,selected.anchor);
 }
}
