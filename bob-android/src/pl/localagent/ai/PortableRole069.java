package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Portable visible observation roles only, not a proof or automatic authority. */
final class PortableRole069{
 static final String KEY="portable_confirm069",PREFIX="B69-";
 static String exportName(String text){if(text==null||text.length()>400)return null;Matcher m=Pattern.compile("(?iu)poka[zż] kod sposobu\\s+(.+)").matcher(text.trim().replaceFirst("[.!?]+$",""));if(!m.matches())return null;String name=GoalWorkflowShape068.label(m.group(1));return name==null?"":name;}
 static String code(JSONObject row)throws Exception{
  if(row==null||!GoalWorkflowShape068.verifiedShape(row)||!"paired".equals(row.optString("mode")))return null;
  List<String> sig=GoalWorkflowShape068.signature(row.optJSONArray("types"));JSONArray steps=row.optJSONArray("steps");if(!GoalWorkflowShape068.validRoles(steps,sig,"paired"))return null;
  List<String> pairs=new ArrayList<>();for(int i=0;i<sig.size();i++)pairs.add(sig.get(i).substring(1).toUpperCase(Locale.ROOT)+"-"+steps.getJSONArray(i).getString(1).toUpperCase(Locale.ROOT));return PREFIX+String.join("+",pairs);
 }
 static String export(String raw,String project,String name,long clock)throws Exception{
  JSONObject row=null;for(JSONObject r:GoalWorkflowShape068.records(raw,clock))if(project.equals(r.optString("project"))&&name.equals(r.optString("name")))row=r;
  String c=code(row);if(c==null)return "Nie mam takiego sprawdzonego nazwanego sposobu w tym projekcie.";
  return "Kod sposobu: "+c+"\nSkopiuj go na drugie urządzenie. Napisz „Sprawdź kod sposobu "+c+": [nowe pliki w tej samej kolejności]”. To tylko typy odczytów, bez nazw plików, wyników, nazwy sposobu i identyfikatora projektu. Na drugim urządzeniu Bob pokaże plan do potwierdzenia; po rzeczywistym sprawdzeniu możesz go zapamiętać.";
 }
 static GoalFlow068.Goal hold(){return new GoalFlow068.Goal("hold",Collections.emptyList(),Collections.emptyList(),"portable_scope");}
 static GoalFlow068.Goal parse(String text){
  if(text==null||text.length()>1600||!Pattern.compile("(?iu)^sprawd[źz](?: mi)? kod sposobu\\b").matcher(text.trim()).find())return null;
  Matcher m=Pattern.compile("(?iu)sprawd[źz](?: mi)? kod sposobu\\s+(B69-[A-Za-z0-9+\\-]{1,140}):\\s*(.+)").matcher(text.trim().replaceFirst("[.!?]+$",""));
  if(!m.matches()||!GoalFlow068.validText(text))return hold();
  List<String> targets=GoalFlow068.replyTargets(m.group(2));if(targets==null||targets.size()<2||targets.size()>6)return hold();
  Matcher names=ArtifactIntent065.PATH.matcher(m.group(2));int count=0;while(names.find())count++;if(count!=targets.size())return hold();
  String[] pairs=m.group(1).substring(PREFIX.length()).toLowerCase(Locale.ROOT).split("\\+",-1);if(pairs.length!=targets.size())return hold();
  List<String> sig=GoalWorkflowShape068.types(targets),kinds=new ArrayList<>();Set<String> distinct=new HashSet<>();
  for(int i=0;i<pairs.length;i++){String[] q=pairs[i].split("-",-1);if(q.length!=2||!sig.get(i).equals("."+q[0])||!PairedGoal068.compatible(q[1],targets.get(i)))return hold();kinds.add(q[1]);distinct.add(q[1]);}
  if(distinct.size()<2)return hold();
  GoalFlow068.Goal g=new GoalFlow068.Goal("paired",targets,new ArrayList<>(new LinkedHashSet<>(sig)),"portable");g.paired=kinds;return g;
 }
 static boolean same(GoalFlow068.Goal a,GoalFlow068.Goal b){return a!=null&&b!=null&&"portable".equals(a.reason)&&"portable".equals(b.reason)&&"paired".equals(a.mode)&&"paired".equals(b.mode)&&a.targets.equals(b.targets)&&a.formats.equals(b.formats)&&a.paired.equals(b.paired);}
}
