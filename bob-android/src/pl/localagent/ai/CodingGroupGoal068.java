package pl.localagent.ai;
import java.io.*;
import java.util.*;
import org.json.*;
/** Two independent pure-helper fixes, one combined caller test proof. No project execution. */
final class CodingGroupGoal068{
 static final String STALE="Projekt, dowody lub testy całej pary zmieniły się podczas kontroli. Ponów diagnozę.",HOLD="Nie potwierdziłem bezpiecznego wspólnego rozwiązania w obu plikach. Nie przygotowałem częściowej poprawki.",STOP="Zatrzymałem sprawdzanie wspólnej naprawy. Nie zapisałem plików.";
 static class Facts{
  final String project,regular,composed;final List<String> inventory,normal;final Map<String,String> sources;final Map<String,Map<String,String>> csvs;
  Facts(String p,List<String> i,List<String> n,Map<String,String>s,Map<String,Map<String,String>>c,String r,String m){project=p;inventory=i;normal=n;sources=s;csvs=c;regular=r;composed=m;}
  String stamp(Map<String,String> edits)throws Exception{
   StringBuilder b=new StringBuilder(project).append('\n').append(ExampleMemory059.digest(regular)).append('\n').append(ExampleMemory059.digest(composed)).append('\n');
   for(String p:inventory)b.append(p).append('\n');
   for(String p:new TreeSet<>(sources.keySet()))b.append(p).append('=').append(ExampleMemory059.digest(edits.getOrDefault(p,sources.get(p)))).append('\n');
   for(String p:new TreeSet<>(csvs.keySet()))for(String n:new TreeSet<>(csvs.get(p).keySet()))b.append(p).append(':').append(n).append('=').append(ExampleMemory059.digest(csvs.get(p).get(n))).append('\n');
   return ExampleMemory059.digest(b.toString());
  }
 }
 static class Result{final String answer,marker,after;final Map<String,String> edits;final int total;Result(String a,Map<String,String>e,String m,String z,int t){answer=a;edits=e;marker=m;after=z;total=t;}}
 static List<String> evaluate(List<CodingWorkflow068.Bundle> bs,String source)throws Exception{
  List<String> v=new ArrayList<>();for(CodingWorkflow068.Bundle b:bs){List<String> r=b.evaluate.run(source);if(r.size()!=b.baseline.size()||r.contains("unknown"))throw new IOException(HOLD);v.addAll(r);}return v;
 }
 static boolean all(List<String> r){return !r.isEmpty()&&Collections.frequency(r,"pass")==r.size();}
 static List<CodingWorkflow068.Bundle> bundles(Facts f,String p,String expanded)throws Exception{
  ReviewChecks068.Bundles x=ReviewChecks068.bundlemap(p,expanded,f.csvs.get(p),f.project,f.regular,f.composed,f.sources,new TreeSet<>(f.inventory));
  List<CodingWorkflow068.Bundle> b=new ArrayList<>(x.cases.values());
  if(!x.unknown.isEmpty()||b.isEmpty()||b.stream().anyMatch(a->a.numericRows==null||a.baseline.contains("unknown")))throw new IOException(HOLD);
  return b;
 }
 static String unique(String p,List<CodingWorkflow068.Bundle> bs){
  Set<String> choices=new TreeSet<>();for(CodingWorkflow068.Bundle b:bs)if(b.baseline.contains("fail"))try{String n=b.propose.run();if(n!=null)choices.add(n);}catch(Exception e){}
  List<String> winners=new ArrayList<>();for(String n:choices)try{if(CodingWorkflow068.syntax(p,n).valid&&all(evaluate(bs,n)))winners.add(n);}catch(Exception e){}
  return winners.size()==1?winners.get(0):null;
 }
 static Result inspect(String goal,Facts f)throws Exception{
  if(f==null||!CodingWorkflow068.names(goal,"py|gd|csv").isEmpty())return null;
  Set<String> paths=new TreeSet<>(f.inventory);
  DiagnosisProtocol.Scan rank=DiagnosisProtocol.rank(new JSONArray(f.sources.keySet()),f.sources::get,goal);if(rank.skipped>0)return null;
  String caller=null,expanded=null;Set<String> leaves=null;
  for(DiagnosisProtocol.Candidate c:rank.candidates){
   if(c.score<5||!f.normal.contains(c.path))continue;
   try{HelperComposition066.Composition comp=HelperComposition066.compose(c.path,paths,f.sources,Collections.emptyMap());Set<String> other=new TreeSet<>(f.normal);other.remove(c.path);
    if(!comp.used.equals(other))continue;if(caller!=null)return null;caller=c.path;expanded=comp.source;leaves=other;
   }catch(Exception e){}
  }
  if(caller==null)return null;
  Map<String,List<CodingWorkflow068.Bundle>> bs=new TreeMap<>();Map<String,List<String>> baseline=new TreeMap<>();
  try{for(String p:f.normal){List<CodingWorkflow068.Bundle> b=bundles(f,p,p.equals(caller)?expanded:f.sources.get(p));List<String> v=evaluate(b,p.equals(caller)?expanded:f.sources.get(p));if(v.size()<3||!v.contains("fail"))return null;bs.put(p,b);baseline.put(p,v);}}
  catch(Exception e){return null;}
  List<String> labels=new ArrayList<>();for(String p:leaves)labels.add(ProjectAudit052.label(p));
  String head="Cel obejmuje wspólne obliczenie "+ProjectAudit052.label(caller)+", które rzeczywiście korzysta z "+String.join(", ",labels)+". Wszystkie trzy mają własne niezależne próby.";
  Result hold=new Result(head+" "+HOLD,null,null,null,0);
  Map<String,String> edits=new TreeMap<>();int bytes=0;
  for(String p:leaves){String n=unique(p,bs.get(p));if(n==null)return hold;String old=f.sources.get(p);if(old.contains("\r\n")&&!old.replace("\r\n","").contains("\n"))n=n.replace("\r\n","\n").replace("\n","\r\n");edits.put(p,n);bytes+=old.getBytes(java.nio.charset.StandardCharsets.UTF_8).length;}if(bytes>4000)return hold;
  try{
   for(String p:leaves){HelperComposition066.Composition partial=HelperComposition066.compose(caller,paths,f.sources,Collections.singletonMap(p,edits.get(p)));if(!partial.used.equals(leaves)||all(evaluate(bs.get(caller),partial.source)))return hold;}
   HelperComposition066.Composition after=HelperComposition066.compose(caller,paths,f.sources,edits);if(!after.used.equals(leaves)||!all(evaluate(bs.get(caller),after.source)))return hold;
  }catch(Exception e){return hold;}
  int before=0,total=0;for(List<String> v:baseline.values()){before+=Collections.frequency(v,"pass");total+=v.size();}
  List<String> c=baseline.get(caller);
  StringBuilder out=new StringBuilder(head).append("\nKażda pojedyncza zmiana nadal nie zalicza pełnego wyniku w ").append(ProjectAudit052.label(caller)).append(". Razem: przed ").append(before).append("/").append(total).append(", po ").append(total).append("/").append(total).append(" niezależnych prób; wynik końcowy ").append(Collections.frequency(c,"pass")).append("/").append(c.size()).append(" → ").append(c.size()).append("/").append(c.size()).append(".");
  for(String p:leaves){List<String> v=baseline.get(p);out.append("\n").append(ProjectAudit052.label(p)).append(": przed ").append(Collections.frequency(v,"pass")).append("/").append(v.size()).append(", po ").append(v.size()).append("/").append(v.size()).append(".");}
  return new Result(out.toString(),edits,f.stamp(Collections.emptyMap()),f.stamp(edits),total);
 }
 static int verifyApplied(Facts f,String after)throws Exception{
  if(f==null||!after.equals(f.stamp(Collections.emptyMap())))throw new IOException(STALE);
  int total=0;Set<String> paths=new TreeSet<>(f.inventory);
  for(String p:f.normal){String source=f.sources.get(p);try{source=HelperComposition066.compose(p,paths,f.sources,Collections.emptyMap()).source;}catch(Exception e){}
   List<String> v=evaluate(bundles(f,p,source),source);if(!all(v))throw new IOException(HOLD);total+=v.size();
  }return total;
 }
}
