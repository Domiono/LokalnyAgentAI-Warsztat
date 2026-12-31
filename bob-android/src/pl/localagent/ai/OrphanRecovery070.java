package pl.localagent.ai;
import org.json.*;
import java.util.*;
/** Exact pre-orphan recovery precedence. No IO adapters or generic replay. */
final class OrphanRecovery070{
 static final String HOLD="Nie potwierdziłem zapisu przerwanego zadania w tym projekcie. Niczego nie uruchamiam ponownie.";
 static class Route{
  final String kind,control;final GoalFlow068.Action plan;
  Route(String kind,String control,GoalFlow068.Action plan){this.kind=kind;this.control=control;this.plan=plan;}
 }
 static JSONObject precedingAnchor(JSONArray h){
  JSONObject row=h.optJSONObject(h.length()-2);
  return row!=null&&!row.optBoolean("context_reset")&&"assistant".equals(row.optString("role"))?row.optJSONObject("anchor"):null;
 }
 static String latestHash(JSONArray h)throws Exception{return TextWorkshop065.digest(h.getJSONObject(h.length()-1).optString("content"));}
 static boolean uniqueLatest(JSONArray h)throws Exception{
  String hash=latestHash(h);for(int i=h.length()-2;i>=0;i--){JSONObject row=h.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset"))break;
   if("user".equals(row.optString("role"))&&hash.equals(TextWorkshop065.digest(row.optString("content"))))return false;
  }return true;
 }
 static boolean exactPngOrphan(DerivedGoal068.Host host,JSONArray h,JSONObject spec)throws Exception{
  if(spec==null)return false;
  String latest=latestHash(h),raw=MeasurementFollow067.sourceText(h,spec.optString("goal_sha"));
  DerivedGoal068.Goal original=DerivedGoal068.request(raw);
  if(original!=null&&original.control==null)return latest.equals(spec.optString("goal_sha"))&&uniqueLatest(h);
  JSONObject proof=DerivedFollow068.proofFor(host,spec,h),prior=precedingAnchor(h);
  if(proof==null||prior==null)return false;
  JSONObject parent=proof.getJSONObject("parent");DerivedFollow068.Follow follow=DerivedFollow068.parse(raw);int[] target=follow==null?null:DerivedFollow068.target(follow,parent);
  if(target==null)return false;
  if(follow.output!=null){
   JSONObject expected=DerivedGoal068.anchor(parent);
   for(Iterator<String> it=expected.keys();it.hasNext();){String k=it.next();if(!Objects.equals(expected.opt(k),prior.opt(k)))return false;}
   return latest.equals(spec.optString("goal_sha"));
  }
  JSONObject request=h.optJSONObject(h.length()-3);
  return latest.equals(proof.optString("approval_sha"))&&request!=null&&"user".equals(request.optString("role"))&&spec.optString("goal_sha").equals(TextWorkshop065.digest(request.optString("content")))&&GoalContract068.canonical(DerivedFollow068.proposal(parent,raw,target[0],proof.optString("proposed"))).equals(GoalContract068.canonical(prior));
 }
 static boolean exactWavOrphan(String project,JSONArray h,JSONObject spec,GoalFlow068.ScopeStore workflow)throws Exception{
  if(spec==null)return false;
  JSONObject prior=precedingAnchor(h);if(prior==null||!project.equals(prior.optString("project")))return false;
  String text=h.getJSONObject(h.length()-1).optString("content");
  WavTrimFollow068.Mode mode=WavTrimFollow068.reply(text,prior);
  if(mode==null||!Arrays.asList("copy","accept","choose").contains(mode.kind))return false;
  GoalFlow068.Action original=GoalFlow068.restore(h,prior,project,workflow);
  if(original==null||!original.targets.contains(spec.optString("source")))return false;
  String source=spec.optString("source");
  if("choose".equals(mode.kind)){
   JSONObject choice=prior.optJSONObject(WavTrimFollow068.CHOICE);JSONArray paths=choice==null?null:choice.optJSONArray("paths");
   if(paths==null||mode.index<1||mode.index>paths.length()||!source.equals(paths.optString(mode.index-1)))return false;
   if(!choice.isNull("output")&&!spec.optString("output").equals(choice.optString("output")))return false;
  }else if("accept".equals(mode.kind)){
   JSONObject offer=prior.optJSONObject(WavTrimFollow068.OFFER_KEY);JSONArray paths=offer==null?null:offer.optJSONArray("paths");
   if(paths==null||paths.length()!=1||!source.equals(paths.optString(0)))return false;
  }else{
   List<String> paths=new ArrayList<>();for(String p:original.targets)if(p.toLowerCase(Locale.ROOT).endsWith(".wav"))paths.add(p);
   if(paths.size()!=1||!source.equals(paths.get(0)))return false;
  }
  return mode.output==null||mode.output.equals(spec.optString("output"));
 }
 static boolean exactPlanOrphan(JSONArray h,JSONObject saved)throws Exception{
  if(!GoalFlow068.orphanedStatus(h,saved))return false;
  String latest=latestHash(h);if(latest.equals(saved.optString("source068")))return uniqueLatest(h);
  JSONObject prior=precedingAnchor(h);
  if(prior==null||!prior.optBoolean("goal_flow068")||!saved.optString("project").equals(prior.optString("project"))||!saved.optString("source068").equals(prior.optString("source068")))return false;
  String phase=prior.optString("phase068");
  JSONObject revision=saved.optJSONObject(GoalRevision068.KEY);
  if(revision!=null&&latest.equals(revision.optString("confirm_sha"))){
   JSONObject candidate=prior.optJSONObject(GoalRevision068.CANDIDATE),request=h.optJSONObject(h.length()-3);
   if(!"revision_confirm".equals(phase)||candidate==null||request==null||!"user".equals(request.optString("role"))||!revision.optString("request_sha").equals(TextWorkshop065.digest(request.optString("content"))))return false;
   for(String k:Arrays.asList("old","new","request_sha","prefix"))if(!Objects.equals(revision.opt(k),candidate.opt(k)))return false;
   return true;
  }
  if(latest.equals(saved.optString("metric_source068")))return Arrays.asList("metric","hash_expected").contains(phase);
  if(latest.equals(saved.optString("target_source068")))return "targets".equals(phase);
  if(latest.equals(saved.optString(GoalFlow068.FAMILY_CHOICE)))return "family".equals(phase);
  if(latest.equals(saved.optString("reuse_confirm068")))return "reuse_confirm".equals(phase);
  if(latest.equals(saved.optString(PortableRole069.KEY)))return "portable_confirm".equals(phase);
  if("resolve".equals(phase)){JSONArray pairs=saved.optJSONArray("overrides068");if(pairs!=null)for(int i=0;i<pairs.length();i++){JSONObject p=pairs.optJSONObject(i);if(p!=null&&latest.equals(p.optString("source")))return true;}}
  return false;
 }
 static Route select(JSONArray h,String text,String project,DerivedGoal068.Host png,ArtifactReceipt068.Store wav,GoalFlow068.ScopeStore scope,GoalFlow068.ScopeStore workflow,GoalRunner068.Store checkpoint)throws Exception{
  if(h==null||!"orphan".equals(ConversationFailure070.boundary(h))||!GoalFlow068.validText(text))return null;
  JSONObject last=h.optJSONObject(h.length()-1);
  if(last==null||last.optBoolean("context_reset"))return null;
  boolean status=TaskStatus067.request(text),resume=GoalFlow068.explicitResume(text);
  DerivedGoal068.Goal d=DerivedGoal068.request(text);
  boolean pngVerify=d!=null&&"verify".equals(d.control);
  String w=null;try{w=WavTrimFollow068.controlRequest(text,null,h,wav,project);}catch(Exception ignored){}
  boolean wavVerify="verify".equals(w);
  if(!(status||resume||pngVerify||wavVerify))return null;
  List<Route> found=new ArrayList<>();
  if(project!=null&&png!=null&&(status||pngVerify))try{
   JSONObject row=ArtifactReceipt068.load(png.store);
   if(exactPngOrphan(png,h,DerivedGoal068.active(png,null,h,row)))found.add(new Route("png",status?"status":"verify",null));
  }catch(Exception ignored){}
  if(project!=null&&wav!=null&&(status||wavVerify))try{
   JSONObject row=ArtifactReceipt068.load(wav);
   if(exactWavOrphan(project,h,WavTrimFollow068.active(project,null,h,row),workflow))found.add(new Route("wav",status?"status":"verify",null));
  }catch(Exception ignored){}
  if(project!=null&&(status||resume))try{
   JSONObject saved=GoalFlow068.storedScope(scope),row=GoalRunner068.load(checkpoint);
   if(saved!=null&&row!=null&&exactPlanOrphan(h,saved)&&project.equals(saved.optString("project"))&&project.equals(row.optString("project"))&&saved.optString("source068").equals(row.optString("goal_sha"))&&saved.optString("plan_sha068").equals(row.optString("plan_sha"))){
    GoalFlow068.Action restored=GoalFlow068.request(h,null,text,project,scope,workflow);
    if(restored!=null&&restored.goal!=null&&(status&&"status_checkpoint".equals(restored.operation)||resume&&restored.resume&&restored.operation==null))found.add(new Route("plan","",restored));
   }
  }catch(Exception ignored){}
  if(found.size()==1)return found.get(0);
  // A stale explicit recovery must not reach the later generic resume route,
  // which can otherwise find an older checkpoint in history.
  if(resume||pngVerify||wavVerify||found.size()>1)return new Route("hold","",null);
  return null; // ordinary status after unknown orphan uses existing truthful boundary
 }
}
