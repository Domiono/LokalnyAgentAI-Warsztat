package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Same validated measurement on another file; no inferred write or prior hash expectation. */
final class MeasurementFollow067{
 static final String HOLD="Nie potwierdziłem, jaki pomiar pliku mam kontynuować. Najpierw wykonaj jedno sprawdzenie pliku w bieżącym projekcie.",BAD="Nie potwierdziłem nowego pliku dla tego samego pomiaru. Podaj plik właściwego typu; nie zmieniam rodzaju pomiaru.";
 static final Map<String,String> KINDS=new HashMap<>();
 static{KINDS.put("csvstructure",".csv");KINDS.put("json",".json");KINDS.put("glbmeta",".glb");KINDS.put("glb",".glb");KINDS.put("png",".png");KINDS.put("wav",".wav");KINDS.put("zip",".zip");KINDS.put("hash",null);}
 static final Pattern EXACT=Pattern.compile("(?iu)(?:a w przypadku pliku|sprawd(?:ź|z) tak samo (?:plik|w pliku)|a tak samo w pliku) ([A-Za-z0-9_./-]{1,160})[?!.]?");
 static final Pattern BAD_PREFIX=Pattern.compile("^(?:sprawdz tak samo (?:plik|w pliku)|a tak samo w pliku|a w przypadku pliku)\\b");
 static class Cmd{String path;boolean explicit;Cmd(String p,boolean e){path=p;explicit=e;}}
 static Cmd request(String text){
  if(text==null||text.length()>300)return null;Matcher m=EXACT.matcher(text.trim());if(m.matches())return new Cmd(m.group(1).replaceFirst("[?!.]+$",""),true);
  ReadonlyFollow065.Cmd prior=ReadonlyFollow065.request(text);if(prior!=null&&"file".equals(prior.mode))return new Cmd(prior.value,false);
  return BAD_PREFIX.matcher(NaturalChat.fold(text)).lookingAt()?new Cmd("",true):null;
 }
 static String sourceText(JSONArray h,String source)throws Exception{
  for(int i=h.length()-1;i>=Math.max(0,h.length()-40);i--){JSONObject row=h.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset"))break;
   if("user".equals(row.optString("role"))&&TextWorkshop065.digest(row.optString("content")).equals(source))return row.optString("content");
  }return null;
 }
 static ArtifactIntent065.Cmd parseSource(String raw){
  if(raw==null||raw.isEmpty())return null;
  try{
   ArtifactIntent065.Cmd health=FileHealth067.explicit(raw);if(health!=null)return health;
   ReadCorrection066.Step p=ReadCorrection066.parse(raw);if(p==null||p.ops.isEmpty())return null;
   String path=p.ops.get(0).args[0];List<String> kinds=new ArrayList<>();
   for(NaturalReadPlan066.Read op:p.ops){if(!path.equals(op.args[0])||!KINDS.containsKey(op.kind)||kinds.contains(op.kind))return null;kinds.add(op.kind);}
   return new ArtifactIntent065.Cmd(path,kinds,p.ambiguous);
  }catch(Exception e){return null;}
 }
 static JSONObject marker(String source,List<String> kinds,String choice)throws Exception{
  return new JSONObject().put("measurement_source067",source).put("measurement_kinds067",new JSONArray(kinds)).put("measurement_choice067",choice);
 }
 static JSONObject add(JSONObject base,JSONObject marker)throws Exception{
  if(marker!=null)for(Iterator<String> it=marker.keys();it.hasNext();){String k=it.next();base.put(k,marker.get(k));}return base;
 }
 static JSONObject evidence(JSONArray h,JSONObject prior,String project,String text,ArtifactIntent065.Cmd cmd)throws Exception{
  ArtifactIntent065.Cmd n=parseSource(text);
  if(n!=null&&n.path.equals(cmd.path)&&n.kinds.equals(cmd.kinds)&&n.ambiguous==cmd.ambiguous)return marker(TextWorkshop065.digest(text),cmd.kinds,"");
  if(prior==null||!"artifact_intent065".equals(prior.optString("kind"))||!project.equals(prior.optString("project")))return null;
  String source=prior.optString("measurement_source067");ArtifactIntent065.Cmd original=parseSource(sourceText(h,source));
  ArtifactIntent065.Cmd pick=ArtifactIntent065.choice(text,prior,project);
  if(original!=null&&original.path.equals(cmd.path)&&original.ambiguous&&cmd.kinds.size()==1&&original.kinds.contains(cmd.kinds.get(0))&&pick!=null&&pick.path.equals(cmd.path)&&pick.kinds.equals(cmd.kinds))return marker(source,cmd.kinds,text);
  return null;
 }
 static List<String> kinds(JSONObject a){
  JSONArray arr=a.optJSONArray("measurement_kinds067");if(arr==null)return null;ArrayList<String> out=new ArrayList<>();for(int i=0;i<arr.length();i++){String k=arr.optString(i);if(!KINDS.containsKey(k)||out.contains(k))return null;out.add(k);}return out;
 }
 static JSONObject validatedMarker(JSONArray h,JSONObject a,String project)throws Exception{
  if(a==null||project==null||!project.equals(a.optString("project"))||!"project_read".equals(a.optString("kind")))return null;
  String source=a.optString("measurement_source067");
  if(!source.isEmpty()){
   ArtifactIntent065.Cmd o=parseSource(sourceText(h,source));List<String> ks=kinds(a);String choice=a.optString("measurement_choice067");
   if(o==null||ks==null)return null;
   if(o.ambiguous){
    ArtifactIntent065.Cmd chosen=ArtifactIntent065.choice(choice,new JSONObject().put("kind","artifact_intent065").put("project",project).put("path",o.path),project);
    boolean found=false;for(int i=h.length()-1;i>=Math.max(0,h.length()-40);i--){JSONObject row=h.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset"))break;if("user".equals(row.optString("role"))&&choice.equals(row.optString("content"))){found=true;break;}}
    if(chosen==null||!ks.equals(chosen.kinds)||!found)return null;
   }else if(!ks.equals(o.kinds)||!choice.isEmpty())return null;
   return marker(source,ks,choice);
  }
  return null;
 }
 static JSONObject previous(JSONArray h,JSONObject a,String project)throws Exception{
  if(a==null||project==null||!project.equals(a.optString("project"))||!"project_read".equals(a.optString("kind"))||a.optBoolean("file_health_choice067"))return null;
  JSONObject last=h.optJSONObject(h.length()-1),before=h.optJSONObject(h.length()-2);
  if(last==null||before==null||last.optBoolean("context_reset")||before.optBoolean("context_reset")||!"assistant".equals(last.optString("role"))||!"user".equals(before.optString("role")))return null;
  if(a.has("measurement_source067"))return validatedMarker(h,a,project);
  String raw=before.optString("content");if(ReadonlyFollow065.parse(raw)!=null||a.has("readonly_follow065"))return null;
  ArtifactIntent065.Cmd o=parseSource(raw);return o!=null&&!o.ambiguous?marker(TextWorkshop065.digest(raw),o.kinds,""):null;
 }
 static boolean valid(String path,List<String> kinds){
  if(path==null||path.isEmpty()||kinds==null||PersonalMemory.sensitive(path)||!ProjectReadPolicy.scrub(path).equals(path))return false;
  for(String k:kinds){String ext=KINDS.get(k);if(ext!=null&&!path.toLowerCase(Locale.ROOT).endsWith(ext))return false;}return true;
 }
 static String report(String path,List<String> kinds,ReadonlyBatch065.Reader reader){
  ArrayList<NaturalReadPlan066.Read> ops=new ArrayList<>();for(String k:kinds)ops.add(new NaturalReadPlan066.Read(k,k.equals("hash")?new String[]{path,null}:new String[]{path}));
  String result=NaturalReadPlan066.report(new NaturalReadPlan066.Step(ops,null),reader);
  return result.contains(ReadonlyBatch065.FAIL)?BAD:"Kontynuuję ten sam rodzaj pomiaru dla pliku "+path+":\n"+result+"\nOdczyt lokalny, bez zmian.";
 }
}
