package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class ReadCorrection066{
 static final Pattern LEAD=Pattern.compile("^(?:nie o to chodzilo|chodzilo mi o|mialem na mysli|mialam na mysli|mam na mysli|chce jednak)\\b");
 static final Pattern PREFIX=Pattern.compile("(?iu)^(?:nie o to chodzi(?:ł|l)o(?:\\s*[,!.]\\s*|\\s+|$))?(?:(?:chodzi(?:ł|l)o mi o|mia(?:ł|l)(?:em|am) na my(?:ś|s)li|mam na my(?:ś|s)li|chc(?:ę|e) jednak)\\s+)?");
 static final String MISSING="Nie potwierdziłem, którego lokalnego odczytu dotyczy korekta. Podaj plik i co mam sprawdzić.";
 static final String HOLD="Nie potwierdziłem poprawionego rodzaju odczytu. Nie uruchamiam poleceń ani nie zmieniam plików.";
 static class Step{String command;List<NaturalReadPlan066.Read> ops;boolean ambiguous;Step(String c,List<NaturalReadPlan066.Read> o,boolean a){command=c;ops=o;ambiguous=a;}}
 static String request(String text){
  if(text==null||text.length()>400||!LEAD.matcher(NaturalChat.fold(text)).lookingAt())return null;Matcher m=PREFIX.matcher(text);if(!m.lookingAt()||m.end()==0)return null;
  return text.substring(m.end()).trim().replaceAll("^[ .!?]+|[ .!?]+$","");
 }
 static Step parse(String q){
  if(q==null||PersonalMemory.sensitive(q)||!ProjectReadPolicy.scrub(q).equals(q))return null;
  PoliteRead066.Normalized n=PoliteRead066.normalize(q);if(n.hold)return null;q=n.text;
  ReadonlyFollow065.Step s=ReadonlyFollow065.parse(q);
  if(s!=null)return new Step(q,Collections.singletonList(new NaturalReadPlan066.Read(s.kind,s.args)),false);
  ArtifactIntent065.Cmd a=ArtifactIntent065.request(q);
  if(a!=null){ArrayList<NaturalReadPlan066.Read> rows=new ArrayList<>();for(String k:a.kinds)rows.add(new NaturalReadPlan066.Read(k,k.equals("hash")?new String[]{a.path,null}:new String[]{a.path}));return new Step(q,rows,a.ambiguous);}
  String[] keys={"csvstructure","glbmeta","png","wav","zip"};String[] paths={CsvCheck053.request(q),GlbSummary053.request(q),PngInfo052.request(q),WavCheck055.request(q),ZipMetadata056.request(q)};
  for(int i=0;i<keys.length;i++)if(paths[i]!=null)return new Step(q,Collections.singletonList(new NaturalReadPlan066.Read(keys[i],new String[]{paths[i]})),false);
  return null;
 }
 static class Context{Step prior;String source;Context(Step p,String s){prior=p;source=s;}}
 static Context previous(JSONArray history,JSONObject anchor,String project)throws Exception{
  if(anchor==null||project==null||!project.equals(anchor.optString("project"))||!Arrays.asList("project_read","artifact_intent065","read_correction066").contains(anchor.optString("kind")))return null;
  JSONObject last=history.optJSONObject(history.length()-1),before=history.optJSONObject(history.length()-2);
  if(last==null||before==null||last.optBoolean("context_reset")||before.optBoolean("context_reset")||!"assistant".equals(last.optString("role"))||!"user".equals(before.optString("role")))return null;
  String prior,source;
  if("read_correction066".equals(anchor.optString("kind"))){
   source=anchor.optString("source");prior=anchor.optString("command");boolean found=false;
   for(int i=history.length()-1;i>=Math.max(0,history.length()-40);i--){JSONObject row=history.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset"))break;
    if("user".equals(row.optString("role"))&&TextWorkshop065.digest(row.optString("content")).equals(source)){found=true;break;}}
   if(!found)return null;
  }else{prior=anchor.optString("readonly_follow065",before.optString("content"));source=TextWorkshop065.digest(before.optString("content"));}
  Step p=parse(prior);return p==null||p.ops.isEmpty()?null:new Context(p,source);
 }
 static Step rewrite(Step prior,String body){
  if(PersonalMemory.sensitive(body)||!ProjectReadPolicy.scrub(body).equals(body)||ArtifactIntent065.BLOCK.matcher(NaturalChat.fold(body)).find())return null;
  Step d=parse(body);if(d!=null)return d;
  String path=prior.ops.get(0).args[0];ReadonlyFollow065.Cmd shortForm=ReadonlyFollow065.request("A "+body);
  if(shortForm!=null){ReadonlyFollow065.Step r=ReadonlyFollow065.rewrite(ReadonlyFollow065.parse(prior.command),shortForm);if(r!=null)return parse(r.command);
   if(shortForm.mode.equals("file")&&prior.ops.size()==1&&path.lastIndexOf('.')>=0&&shortForm.value.lastIndexOf('.')>=0&&path.substring(path.lastIndexOf('.')).equalsIgnoreCase(shortForm.value.substring(shortForm.value.lastIndexOf('.')))&&prior.command.indexOf(path)==prior.command.lastIndexOf(path))return parse(prior.command.replace(path,shortForm.value));
  }
  if(ArtifactIntent065.PATH.matcher(body).find())return null;
  return parse("Chciałbym wiedzieć "+body+" w pliku "+path);
 }
 static JSONObject evidence(Context c,Step p,String project)throws Exception{return new JSONObject().put("kind","read_correction066").put("project",project).put("source",c.source).put("command",p.command);}
 static String answer(Step r,ReadonlyBatch065.Reader reader){
  ArrayList<String> rows=new ArrayList<>();for(NaturalReadPlan066.Read op:r.ops){try{rows.add(reader.read(op.kind,op.args));}catch(Exception e){rows.add(ArtifactIntent065.BAD);}}
  return "Rozumiem korektę. Sprawdzam: "+r.command+".\n"+String.join("\n",rows);
 }
}
