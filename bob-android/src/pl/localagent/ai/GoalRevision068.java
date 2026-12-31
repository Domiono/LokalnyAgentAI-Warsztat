package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Bounded correction of current unverified target; never changes prefix evidence. */
final class GoalRevision068{
 static final String KEY="revision068",CANDIDATE="revision_candidate068";
 static final Set<String> ACCEPT=new HashSet<>(Arrays.asList("tak","tak sprawdz","tak, sprawdz","tak, popraw zakres","tak popraw zakres","wykonaj poprawiona kontrole")),DECLINE=new HashSet<>(Arrays.asList("nie","anuluj","nie, anuluj"));
 static final String BAD="Nie zmieniłem poprzedniego planu. Mogę zamienić tylko jeden niepotwierdzony plik na inny tego samego formatu; wcześniejsze potwierdzone kroki zostają.",STALE="Nie potwierdziłem aktualnej poprawki zakresu. Poprzedni zapis planu pozostał bez zmian; niczego nie odczytałem.";
 static final String P="[A-Za-z0-9_./-]{1,160}\\.[A-Za-z0-9]{1,8}",PREFIX="(?:nie o to chodzi[łl]o|nie ten plik|to nie ten plik)",READ="(?:sprawd[źz]|odczytaj)";
 interface PairWriter{boolean replace(JSONObject oldScope,JSONObject oldRow,JSONObject newScope,JSONObject newRow)throws Exception;}
 static String norm(String text){return text==null?"":NaturalChat.fold(text).replaceAll("\\s+"," ").trim().replaceFirst("[ .!?]+$","");}
 static boolean looks(String text){return text!=null&&Pattern.compile("^(?:nie o to chodzilo|nie ten plik|to nie ten plik|chodzi(?:lo)? mi o plik|mialem na mysli plik|zamiast\\b)|^sprawdz(?: plik)? .+ zamiast\\b").matcher(norm(text)).find();}
 static String[] parse(String text){if(text==null||text.length()>400)return null;String t=text.trim().replaceFirst("[.!?]+$",""),pfx="(?:"+PREFIX+"[:, ]+)?";Matcher m=Pattern.compile("(?iu)"+pfx+READ+" (?:plik )?("+P+") zamiast (?:pliku )?("+P+")").matcher(t);if(m.matches())return new String[]{m.group(2),m.group(1)};
  m=Pattern.compile("(?iu)"+pfx+"zamiast (?:pliku )?("+P+")[, ]+"+READ+" (?:plik )?("+P+")").matcher(t);if(m.matches())return new String[]{m.group(1),m.group(2)};
  m=Pattern.compile("(?iu)"+PREFIX+"[:, ]+(?:"+READ+" (?:plik )?|zr[oó]b to dla (?:pliku )?)("+P+")").matcher(t);if(m.matches())return new String[]{null,m.group(1)};m=Pattern.compile("(?iu)(?:chodzi(?:[łl]o)? mi o plik|mia[łl]em na my[śs]li plik) ("+P+")").matcher(t);return m.matches()?new String[]{null,m.group(1)}:null;}
 static JSONArray descriptors(List<GoalFlow068.Step> steps)throws Exception{JSONArray out=new JSONArray();int i=0;for(GoalFlow068.Step s:steps){JSONObject args=new JSONObject().put("path",s.path).put("requested",s.requested);if(s.expected!=null)args.put("expected",s.expected);out.put(new JSONObject().put("id","s"+(++i)).put("tool",s.kind).put("args",args).put("effect","local_read"));}return out;}
 static boolean proof(JSONObject plan,JSONObject row)throws Exception{
  if(row==null||!"blocked".equals(row.optString("phase"))||!"unverified".equals(row.optString("reason"))||row.optInt("next")<1||row.optInt("next")>=plan.getJSONArray("steps").length()||row.optInt("attempts")>=GoalRunner068.MAX_ATTEMPTS)return false;
  for(String key:Arrays.asList("goal_sha","project","plan_sha"))if(!row.optString(key).equals(plan.optString(key)))return false;
  JSONArray steps=plan.getJSONArray("steps"),ids=row.getJSONArray("ids"),reports=row.getJSONArray("reports");if(ids.length()!=steps.length()||reports.length()!=row.getInt("next"))return false;
  for(int i=0;i<steps.length();i++)if(!ids.getString(i).equals(steps.getJSONObject(i).optString("id")))return false;
  for(int i=0;i<reports.length();i++){JSONObject d=steps.getJSONObject(i),r=reports.getJSONObject(i).getJSONObject("result"),e=r.getJSONObject("evidence");String report=r.getString("message");if(!GoalContract068.validResult(d,r)||!GoalFlow068.reportVerified(d.optString("tool"),d.getJSONObject("args").optString("path"),report)||!GoalFlow068.verifiedExpected(d,report)||e.length()!=3||!GoalContract068.digest(report).equals(e.optString("report_sha"))||!GoalContract068.digest(d).equals(e.optString("step_sha"))||!"bounded_tool_report".equals(e.optString("scope"))||PersonalMemory.sensitive(report)||!ProjectReadPolicy.scrub(report).equals(report))return false;}
  return true;
 }
 static final class Prepared{JSONObject candidate,scope,row,plan;GoalFlow068.Action old;List<GoalFlow068.Step> steps;Prepared(JSONObject c,JSONObject s,JSONObject r,JSONObject p,GoalFlow068.Action a,List<GoalFlow068.Step> st){candidate=c;scope=s;row=r;plan=p;old=a;steps=st;}}
 static Prepared prepare(JSONArray history,JSONObject a,String text,GoalFlow068.Host host){
  try{
   if(a==null||!host.scope.valid()||!host.project.equals(a.optString("project"))||!a.optBoolean("goal_flow068")||!Arrays.asList("paused","revision_confirm").contains(a.optString("phase068"))||!GoalFlow068.validText(text))return null;
   String[] parsed=parse(text);if(parsed==null)return null;
   JSONObject scope=GoalFlow068.storedScope(host.scopeStore);if(scope==null||!scope.optString("source068").equals(a.optString("source068"))||!scope.optString("plan_sha068").equals(a.optString("plan_sha068"))||scope.has(KEY)||scope.has("overrides068")||scope.has(GoalFlow068.AUTO_FIELD)||scope.has("reuse_record068"))return null;
   GoalFlow068.Action old=GoalFlow068.restore(history,scope,host.project,host.workflow);if(old==null||!Arrays.asList("health","dimensions","metadata","structure","audio","hash").contains(old.goal.mode)||old.goal.expected!=null||old.goal.targets.isEmpty()||!old.goal.targets.equals(old.targets))return null;
   List<GoalFlow068.Step> steps=GoalFlow068.skeleton(old.goal,old.targets);if(steps==null)return null;
   JSONObject original=GoalContract068.build(scope.optString("source068"),host.project,descriptors(steps),"none",GoalFlow068.MAX_STEPS),row=GoalRunner068.load(host.checkpoint);
   if(!scope.optString("plan_sha068").equals(original.optString("plan_sha"))||!proof(original,row))return null;
   int prefix=row.getInt("next");String failing=steps.get(prefix).requested,newPath=parsed[1];
   if(parsed[0]!=null&&!parsed[0].equals(failing))return null;
   for(int i=0;i<prefix;i++)if(steps.get(i).requested.equals(failing))return null;
   if(!GoalFlow068.lexical(newPath)||!GoalFlow068.ext(newPath).equals(GoalFlow068.ext(failing))||old.targets.stream().anyMatch(x->x.equalsIgnoreCase(newPath)))return null;
   GoalFlow068.Resolution resolved=host.resolver.locate(newPath);if(!newPath.equals(resolved.path))return null;
   for(GoalFlow068.Step s:steps)if(s.requested.equals(failing))s.path=newPath;
   JSONObject plan=GoalContract068.build(scope.optString("source068"),host.project,descriptors(steps),"none",GoalFlow068.MAX_STEPS);
   JSONArray prev=original.getJSONArray("steps"),next=plan.getJSONArray("steps");if(prev.length()!=next.length())return null;for(int i=0;i<prefix;i++)if(!GoalContract068.canonical(prev.getJSONObject(i)).equals(GoalContract068.canonical(next.getJSONObject(i))))return null;
   JSONObject packet=new JSONObject().put("old",failing).put("new",newPath).put("request_sha",TextWorkshop065.digest(text)).put("checkpoint_sha",GoalContract068.digest(row)).put("scope_sha",GoalContract068.digest(scope)).put("prefix",prefix);
   return new Prepared(packet,scope,row,plan,old,steps);
  }catch(Exception e){return null;}
 }
 static TextWorkshop065.Result propose(JSONArray h,GoalFlow068.Action a,GoalFlow068.Host host)throws Exception{
  String raw=MeasurementFollow067.sourceText(h,a.source);Prepared p=prepare(h,a.keep,raw,host);if(p==null)return new TextWorkshop065.Result(BAD,a.keep);
  JSONObject c=p.candidate,anchor=new JSONObject(a.keep.toString()).put("phase068","revision_confirm").put(CANDIDATE,c);
  return new TextWorkshop065.Result("Zastąpię tylko niepotwierdzony plik "+c.getString("old")+" plikiem "+c.getString("new")+". Zachowam "+c.getInt("prefix")+" wcześniej potwierdzonych wyników z chwili ich odczytu. Wykonać poprawioną kontrolę? Niczego jeszcze nie odczytałem.",anchor);
 }
 static Map<String,String> override(JSONArray h,JSONObject detail,List<String> targets)throws Exception{
  if(detail==null||!GoalContract068.keys(detail,"old","new","request_sha","confirm_sha","prefix"))return null;
  String old=detail.optString("old"),newPath=detail.optString("new"),req=MeasurementFollow067.sourceText(h,detail.optString("request_sha")),confirmation=MeasurementFollow067.sourceText(h,detail.optString("confirm_sha"));String[] p=parse(req);
  if(!GoalFlow068.validText(req)||p==null||p[0]!=null&&!p[0].equals(old)||!p[1].equals(newPath)||!ACCEPT.contains(norm(confirmation))||!(detail.opt("prefix") instanceof Integer)||detail.optInt("prefix")<1||detail.optInt("prefix")>=GoalFlow068.MAX_STEPS||!targets.contains(old)||targets.stream().anyMatch(x->x.equalsIgnoreCase(newPath))||!GoalFlow068.lexical(newPath)||!GoalFlow068.ext(old).equals(GoalFlow068.ext(newPath)))return null;
  return Collections.singletonMap(old,newPath);
 }
 static TextWorkshop065.Result confirm(JSONArray h,GoalFlow068.Action a,GoalFlow068.Host host)throws Exception{
  JSONObject detail=a.keep==null?null:a.keep.optJSONObject(CANDIDATE);String raw=detail==null?null:MeasurementFollow067.sourceText(h,detail.optString("request_sha"));
  Prepared p=raw==null?null:prepare(h,a.keep,raw,host);String yes=MeasurementFollow067.sourceText(h,a.source);
  if(p==null||!ACCEPT.contains(norm(yes))||!GoalContract068.canonical(p.candidate).equals(GoalContract068.canonical(detail))||host.revisionWriter==null)return new TextWorkshop065.Result(STALE,null);
  JSONObject rev=new JSONObject().put("old",detail.getString("old")).put("new",detail.getString("new")).put("request_sha",detail.getString("request_sha")).put("confirm_sha",a.source).put("prefix",detail.getInt("prefix"));
  JSONObject sc=new JSONObject(p.scope.toString()).put(KEY,rev).put("plan_sha068",p.plan.optString("plan_sha")),row=new JSONObject(p.row.toString()).put("plan_sha",p.plan.optString("plan_sha"));
  if(!host.scope.valid()||!host.revisionWriter.replace(p.scope,p.row,sc,row))return new TextWorkshop065.Result(STALE,null);
  GoalFlow068.Action run=p.old;run.fields.put(KEY,rev);run.resume=true;return GoalFlow068.run(h,run,host);
 }
}
