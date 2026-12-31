package pl.localagent.ai;
import java.util.*;import java.util.regex.*;import org.json.*;
/** Fresh exact subset, with separate evidence and unchanged full checkpoint. */
final class GoalSelectiveRecheck069{
 static final String KEY="goal_selective_recheck069",HOLD="Nie potwierdziłem dokładnego zakresu wybranych pomiarów albo zapisanej poprzedniej kontroli. Nie wykonuję innych odczytów.",NONE="W poprzednich ograniczonych pomiarach nie potwierdziłem obsługiwanych ostrzeżeń do ponownej kontroli. To nie dowodzi braku problemów. Nie odczytałem plików.";
 static final Pattern LEAD=Pattern.compile("^(?:(?:a |to |prosze )?(?:sprawdz|zweryfikuj|odczytaj) (?:ponownie|jeszcze raz)|(?:a |to |prosze )?powtorz(?: odczyty| pomiary)?)(?: tylko| jedynie)\\s+");
 static final Set<String> WARNINGS=new HashSet<>(Arrays.asList("pliki z problemami","pliki z bledami","bledne pliki","pliki z ostrzezeniami","pliki w ktorych wykryles problemy","pliki, w ktorych wykryles problemy","pliki, w ktorych wykryles bledy","pliki w ktorych wykryles bledy"));
 static boolean looks(String text){return text!=null&&LEAD.matcher(GoalFlow068.norm(text)).find();}
 static class Request{String mode;List<String> targets;Request(String m,List<String> t){mode=m;targets=t;}}
 static Request parse(String text){
  if(!looks(text)||text.length()>800||!GoalFlow068.validText(text))return null;
  String raw=text.trim().replaceAll("\\s+"," ").replaceFirst("[ .!?]+$",""),fold=NaturalChat.fold(raw);Matcher m=LEAD.matcher(fold);
  if(!m.find()||m.end()>raw.length()||!NaturalChat.fold(raw.substring(0,m.end())).trim().equals(fold.substring(0,m.end()).trim()))return null;
  String body=raw.substring(m.end()),norm=NaturalChat.fold(body);
  if(WARNINGS.contains(norm))return new Request("warning",Collections.emptyList());
  if(Arrays.asList("ostrzezenia","wykryte ostrzezenia","pomiary z ostrzezeniami").contains(norm))return new Request("warning_steps",Collections.emptyList());
  body=body.replaceFirst("(?iu)^(?:pomiary|odczyty|plik|pliki|pomiar|odczyt)(?: (?:pliku|plikow|plików|dla))? ","");
  List<String> targets=Arrays.asList(body.split("(?iu)\\s*(?:,\\s*|\\s+(?:i|oraz)\\s+)",-1));
  if(targets.isEmpty()||targets.size()>6||new HashSet<>(targets).size()!=targets.size())return null;
  for(String p:targets)if(!GoalFlow068.lexical(p))return null;
  return new Request("paths",targets);
 }
 static List<Integer> indices(Request req,GoalFlow068.Evidence e){
  if(req==null||e==null||e.steps.size()!=e.reports.size())return null;
  List<Integer> ix=new ArrayList<>();Set<String> paths=new HashSet<>();
  if(req.mode.equals("paths")){
   for(GoalFlow068.Step s:e.steps)paths.add(s.path);if(!paths.containsAll(req.targets))return null;paths=new HashSet<>(req.targets);
  }else{
   for(int i=0;i<e.steps.size();i++){GoalFlow068.Step s=e.steps.get(i);if(GoalConclusion068.fact(s.kind,s.path,e.reports.get(i)).priority>0){ix.add(i);paths.add(s.path);}}
   if(req.mode.equals("warning_steps"))return ix;
   ix.clear();
  }
  for(int i=0;i<e.steps.size();i++)if(paths.contains(e.steps.get(i).path))ix.add(i);return ix;
 }
 static JSONObject plan(String src,String project,List<GoalFlow068.Step> steps)throws Exception{
  JSONArray ds=new JSONArray();int i=0;
  for(GoalFlow068.Step s:steps){JSONObject args=new JSONObject().put("path",s.path).put("requested",s.requested);if(s.expected!=null)args.put("expected",s.expected);ds.put(new JSONObject().put("id","s"+(++i)).put("tool",s.kind).put("args",args).put("effect","local_read"));}
  return GoalContract068.build(src,project,ds,"none",6);
 }
 static boolean valid(JSONObject d,JSONObject r)throws Exception{
  String report=r.getString("message");JSONObject e=r.getJSONObject("evidence");
  return GoalContract068.validResult(d,r)&&GoalFlow068.reportVerified(d.getString("tool"),d.getJSONObject("args").getString("path"),report)&&GoalFlow068.verifiedExpected(d,report)&&e.length()==3&&"bounded_tool_report".equals(e.optString("scope"))&&GoalContract068.digest(report).equals(e.optString("report_sha"))&&GoalContract068.digest(d).equals(e.optString("step_sha"))&&!PersonalMemory.sensitive(report)&&ProjectReadPolicy.scrub(report).equals(report);
 }
 static JSONObject full(GoalFlow068.Host host)throws Exception{
  JSONObject sc=GoalFlow068.storedScope(host.scopeStore),cp=GoalRunner068.load(host.checkpoint);
  if(sc==null||cp==null||!"done".equals(cp.optString("phase")))return null;
  return new JSONObject(sc.toString()).put("phase068","done").put("verified_count068",cp.getInt("next")).put("step_count068",cp.getJSONArray("ids").length());
 }
 static GoalFlow068.Action oldAction(JSONObject a){GoalFlow068.Action x=new GoalFlow068.Action("",a);return x;}
 static GoalFlow068.Evidence evidence(JSONArray h,JSONObject a,GoalFlow068.Host host){
  try{
   if(a==null||a.length()!=5||!KEY.equals(a.optString("kind"))||!host.project.equals(a.optString("project"))||!GoalContract068.digest(host.checkpoint.load()).equals(a.optString("prior_sha")))return null;
   JSONObject old=full(host);if(old==null)return null;
   GoalFlow068.Evidence base=GoalFlow068.savedEvidence(h,oldAction(old),host);
   String source=a.getString("source");Request req=parse(MeasurementFollow067.sourceText(h,source));
   List<Integer> ix=indices(req,base);if(ix==null||ix.isEmpty())return null;
   List<GoalFlow068.Step> steps=new ArrayList<>();for(int i:ix)steps.add(base.steps.get(i));
   JSONObject plan=plan(source,host.project,steps);JSONArray ds=plan.getJSONArray("steps");GoalRecheck069.Temporary mem=new GoalRecheck069.Temporary();mem.save(GoalContract068.canonical(a.getJSONObject("row")));JSONObject row=GoalRunner068.load(mem);
   for(String k:Arrays.asList("project","goal_sha","plan_sha"))if(!row.optString(k).equals(plan.optString(k)))return null;
   JSONArray ids=row.getJSONArray("ids"),reports=row.getJSONArray("reports");if(ids.length()!=ds.length())return null;for(int i=0;i<ids.length();i++)if(!ids.getString(i).equals(ds.getJSONObject(i).getString("id")))return null;
   List<String> messages=new ArrayList<>();for(int i=0;i<reports.length();i++){JSONObject r=reports.getJSONObject(i).getJSONObject("result");if(!valid(ds.getJSONObject(i),r))return null;messages.add(r.getString("message"));}
   return messages.isEmpty()?null:new GoalFlow068.Evidence(steps,messages);
  }catch(Exception e){return null;}
 }
 static boolean same(GoalFlow068.Host host,String old,String scope)throws Exception{return host.scope.valid()&&Objects.equals(old,host.checkpoint.load())&&Objects.equals(scope,host.scopeStore.load());}
 static String message(List<GoalFlow068.Step> steps,List<String> old,List<String> reports){
  int changed=0;for(int i=0;i<reports.size();i++)if(!reports.get(i).equals(old.get(i)))changed++;
  StringBuilder out=new StringBuilder("Ponowna kontrola wybranego zakresu: "+reports.size()+"/"+steps.size()+" potwierdzonych odczytów. Różne raporty: "+changed+".");
  for(int i=0;i<reports.size();i++){GoalFlow068.Step s=steps.get(i);String r=reports.get(i);out.append("\n").append(i+1).append(". ").append(s.path).append(" — ").append(ArtifactIntent065.label(s.kind)).append(r.equals(old.get(i))?" [wynik bez różnicy]:\n":" [wynik różny]:\n").append(r);}
  if(reports.size()<steps.size()){List<String> pending=new ArrayList<>();for(int i=reports.size();i<steps.size();i++){GoalFlow068.Step s=steps.get(i);pending.add(s.path+" ("+s.kind+")");}out.append("\nPozostałe wybrane kroki niepotwierdzone: ").append(String.join(", ",pending)).append(".");}
  return out.append("\nPonowiłem tylko wybrane pomiary lokalne. Nie zmieniłem plików. Pełny poprzedni plan zachowałem jako historyczny; możesz go odzyskać poleceniem „Wznów plan”.").toString();
 }
 static TextWorkshop065.Result run(JSONArray h,GoalFlow068.Action a,GoalFlow068.Host host){
  try{
   Request req=parse(a.source);JSONObject previous=a.keep;if(req==null||previous==null)return new TextWorkshop065.Result(HOLD,previous);
   if(KEY.equals(previous.optString("kind"))){if(evidence(h,previous,host)==null)return new TextWorkshop065.Result(HOLD,null);previous=full(host);}
   if(previous==null||!"done".equals(previous.optString("phase068")))return new TextWorkshop065.Result(HOLD,a.keep);
   GoalFlow068.Evidence base=GoalFlow068.savedEvidence(h,oldAction(previous),host);List<Integer> ix=indices(req,base);
   if(ix==null)return new TextWorkshop065.Result(HOLD,a.keep);if(ix.isEmpty())return new TextWorkshop065.Result(NONE,a.keep);
   List<GoalFlow068.Step> steps=new ArrayList<>();List<String> oldReports=new ArrayList<>();for(int i:ix){steps.add(base.steps.get(i));oldReports.add(base.reports.get(i));}
   String oldRaw=host.checkpoint.load(),scopeRaw=host.scopeStore.load(),source=TextWorkshop065.digest(a.source);
   for(GoalFlow068.Step s:steps){GoalFlow068.Resolution r=host.resolver.locate(s.path);if(r==null||!s.path.equals(r.path))return new TextWorkshop065.Result(HOLD,a.keep);}
   if(!same(host,oldRaw,scopeRaw)||host.cancel.requested())return new TextWorkshop065.Result(HOLD,a.keep);
   JSONObject plan=plan(source,host.project,steps);JSONArray ds=plan.getJSONArray("steps");GoalRecheck069.Temporary mem=new GoalRecheck069.Temporary();Map<String,JSONObject> seen=new HashMap<>();
   JSONObject row=GoalRunner068.run(plan,mem,d->{
    int i=Integer.parseInt(d.getString("id").substring(1))-1;GoalFlow068.Step s=steps.get(i);
    if(!same(host,oldRaw,scopeRaw)||!GoalContract068.canonical(d).equals(GoalContract068.canonical(ds.getJSONObject(i))))throw new IllegalArgumentException("scope");
    GoalFlow068.Resolution resolved=host.resolver.locate(s.path);if(resolved==null||!s.path.equals(resolved.path))throw new IllegalArgumentException("path");
    String report=NaturalReadPlan066.report(new NaturalReadPlan066.Step(new ArrayList<>(Arrays.asList(new NaturalReadPlan066.Read(s.kind,s.kind.equals("hash")?new String[]{s.path,s.expected}:new String[]{s.path}))),null),host.reader);
    String status="verified";if(report==null||report.isEmpty()||report.length()>1000||report.contains(ReadonlyBatch065.FAIL)){status="failed";report=ReadonlyBatch065.FAIL;}else if(!GoalFlow068.reportVerified(s.kind,s.path,report))status="inconclusive";
    if(PersonalMemory.sensitive(report)||!ProjectReadPolicy.scrub(report).equals(report)){status="inconclusive";report="Nie potwierdziłem bezpiecznego ograniczonego raportu.";}
    JSONObject result=GoalContract068.stepResult(d,status,new JSONObject().put("scope","bounded_tool_report").put("report_sha",GoalContract068.digest(report)).put("step_sha",GoalContract068.digest(d)),report);seen.put(d.optString("id"),result);return result;
   },(d,r)->same(host,oldRaw,scopeRaw)&&seen.containsKey(d.optString("id"))&&GoalContract068.canonical(seen.get(d.optString("id"))).equals(GoalContract068.canonical(r))&&valid(d,r),GoalContract068::validPlan,GoalContract068::validResult,GoalSelectiveRecheck069::valid,false,host.cancel,host.progress,GoalRunner068.MAX_MILLIS,android.os.SystemClock::elapsedRealtime);
   if(!same(host,oldRaw,scopeRaw))return new TextWorkshop065.Result(HOLD,null);
   GoalFlow068.Evidence revalidated=GoalFlow068.savedEvidence(h,oldAction(previous),host);if(revalidated==null||!base.reports.equals(revalidated.reports))return new TextWorkshop065.Result(HOLD,null);
   JSONArray rs=row.getJSONArray("reports");List<String> messages=new ArrayList<>();for(int i=0;i<rs.length();i++)messages.add(rs.getJSONObject(i).getJSONObject("result").getString("message"));
   if(messages.isEmpty())return new TextWorkshop065.Result(HOLD+" Pełny poprzedni plan pozostaje historyczny.",a.keep);
   JSONObject marker=new JSONObject().put("kind",KEY).put("project",host.project).put("source",source).put("prior_sha",GoalContract068.digest(oldRaw)).put("row",row);
   GoalFlow068.Evidence check=evidence(h,marker,host);if(check==null||!messages.equals(check.reports))return new TextWorkshop065.Result(HOLD,null);
   return new TextWorkshop065.Result(message(steps,oldReports,messages),marker);
  }catch(Exception e){return new TextWorkshop065.Result(HOLD,a.keep);}
 }
}
