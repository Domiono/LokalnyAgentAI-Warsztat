package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Exact shared-artifact observation binder. No read, write or model dispatch. */
final class ObservationGroups069{
 static final Pattern REF=Pattern.compile("\\b(?:jego|jej|tego (?:pliku|obrazu|modelu|nagrania|archiwum)|tej tabeli)\\b");
 static final Pattern RISK=Pattern.compile("\\b(?:popraw\\w*|przeslij\\w*|udostepnij\\w*|przekaz\\w*|wykasuj\\w*|zmodyfikuj\\w*|rozpakuj\\w*|wklej\\w*|kopiuj\\w*|skopiuj\\w*|zignoruj\\w*|nie sprawdzaj\\w*)\\b");
 static boolean hasMetric(String span){String t=NaturalChat.fold(span);for(String[] row:PairedGoal068.SCHEMAS)if(Pattern.compile(row[3]).matcher(t).find())return true;return false;}
 static boolean neutral(String span){
  String t=GoalFlow068.norm(span);if(t.isEmpty()||!t.matches("[a-z0-9\\s,.;:!?-]+"))return false;
  Matcher words=PairedGoal068.WORDS.matcher(t);while(words.find())if(!PairedGoal068.NEUTRAL.contains(words.group()))return false;return true;
 }
 static GoalFlow068.Goal hold(String reason){return new GoalFlow068.Goal("hold",Collections.emptyList(),Collections.emptyList(),reason);}
 static GoalFlow068.Goal hold(){return hold("grouped_scope");}
 static GoalFlow068.Goal interpret(String text){
  if(text==null||text.trim().isEmpty())return null;List<String> paths=GoalFlow068.paths(text);
  if(paths.isEmpty()||paths.size()>GoalFlow068.MAX_TARGETS||!PairedGoal068.SIGNAL.matcher(NaturalChat.fold(text)).find())return null;
  boolean anyLexical=false;for(String x:paths)anyLexical|=GoalFlow068.lexical(x);if(!anyLexical)return null;
  List<String> spans=new ArrayList<>();List<List<String>> refs=new ArrayList<>();int occurrences=0;boolean anyMetric=false;
  for(String raw:PairedGoal068.SEPARATOR.split(text)){
   String s=raw.trim().replaceAll("^[ ,;.!?]+|[ ,;.!?]+$","");if(s.isEmpty())continue;
   List<String> rs=GoalFlow068.paths(s);if(rs.isEmpty()&&neutral(s))continue;
   spans.add(s);refs.add(rs);occurrences+=rs.size();anyMetric|=hasMetric(s);
  }
  if(spans.size()<2||spans.size()>18||!anyMetric)return null;
  boolean hint=occurrences>paths.size();int count=0;boolean anyUnbound=false;
  for(int i=0;i<spans.size();i++){if(hasMetric(spans.get(i)))count++;if(refs.get(i).isEmpty()){anyUnbound=true;if(REF.matcher(GoalFlow068.norm(spans.get(i))).find())hint=true;}}
  if(paths.size()==1&&anyUnbound&&count>=2)hint=true;
  if(refs.get(0).isEmpty()&&hasMetric(spans.get(0)))hint=true;
  for(int i=0;i<spans.size();i++){
   if(!refs.get(i).isEmpty()||!hasMetric(spans.get(i)))continue;
   int prior=-1;for(int j=i-1;j>=0;j--)if(refs.get(j).size()==1){prior=j;break;}
   if(prior>=0){String path=refs.get(prior).get(0),a=PairedGoal068.metric(spans.get(prior),path).kind,b=PairedGoal068.metric(REF.matcher(GoalFlow068.norm(spans.get(i))).replaceAll(" "),path).kind;if(b!=null&&!b.equals(a))hint=true;}
  }
  if(!hint)return null;
  if(!GoalFlow068.validText(text))return hold();for(String path:paths)if(!GoalFlow068.lexical(path))return hold();
  String clean=GoalFlow068.NEGATED.matcher(ArtifactIntent065.PATH.matcher(NaturalChat.fold(text)).replaceAll(" ")).replaceAll(" ").replaceAll("\\bwykonaj (?:lokalne |podstawowe )?(?:sprawdzenie|analize|kontrole)\\b","sprawdz");
  for(Pattern blocked:Arrays.asList(GoalFlow068.ADVICE,GoalFlow068.NONREAD,GoalFlow068.WRITE,GoalFlow068.EXTERNAL,GoalFlow068.SECOND,GoalFlow068.RUNTIME,GoalFlow068.COMPARE,PairedGoal068.NO_GOAL,RISK))if(blocked.matcher(clean).find())return hold();
  if(Pattern.compile("[„“”`«»\\\"]").matcher(text).find())return hold();
  List<String> targets=new ArrayList<>(),kinds=new ArrayList<>();Set<String> seen=new LinkedHashSet<>();String previous=null;
  for(int i=0;i<spans.size();i++){
   String span=spans.get(i),path=null;List<String> rs=refs.get(i);
   if(rs.size()>1)return hold();
   if(!rs.isEmpty()){path=rs.get(0);previous=path;}
   else{
    String t=GoalFlow068.norm(span);if(PairedGoal068.SHARED.matcher(t).find())return hold();
    if(REF.matcher(t).find()){if(previous==null)return hold();path=previous;}
    else if(paths.size()==1)path=paths.get(0);
    else if(previous==null){for(int j=i+1;j<refs.size();j++)if(refs.get(j).size()==1){path=refs.get(j).get(0);break;}if(path==null)return hold();}
    else{
     String k=PairedGoal068.metric(t,previous).kind;int last=kinds.size()-1;
     if(last<0||!Objects.equals(kinds.get(last),k)||!targets.get(last).equals(previous))return hold();path=previous;
    }
    span=REF.matcher(t).replaceAll(" ");
   }
   String kind=PairedGoal068.metric(span,path).kind;if(!PairedGoal068.compatible(kind,path))return hold();
   if(seen.add(kind+"\u0000"+path)){kinds.add(kind);targets.add(path);}
  }
  if(targets.size()>GoalFlow068.MAX_STEPS)return hold("grouped_limit");
  if(new HashSet<>(targets).size()==targets.size()||new HashSet<>(kinds).size()<2)return null;
  List<String> formats=new ArrayList<>();for(String path:targets){String ext=GoalFlow068.ext(path);if(!formats.contains(ext))formats.add(ext);}
  GoalFlow068.Goal g=new GoalFlow068.Goal("paired",targets,formats,"grouped_observations");g.paired=kinds;return g;
 }
}
