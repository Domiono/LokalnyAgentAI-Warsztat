package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Evidence-grounded reuse of a pure existing numeric helper, never imports project. */
final class CodingReuse068{
 static class Candidate{final String path,name,next;Candidate(String p,String n,String x){path=p;name=n;next=x;}}
 static String resolved(Set<String>paths,Map<String,String>sources,String from,String mod){
  String[] r=ProjectImportAudit065.resolve(paths,from,mod);if(!"found".equals(r[0]))return null;String t=r[1];
  if(sources.containsKey(t))return t;if(sources.containsKey(t+".py"))return t+".py";if(sources.containsKey(t+"/__init__.py"))return t+"/__init__.py";return null;
 }
 static Map<String,Integer> linked(String path,Set<String>paths,Map<String,String>sources){
  Map<String,Integer> out=new TreeMap<>();
  for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){
   if(e.getKey().equals(path))continue;int i=0;
   for(String line:DiagnosisEvidence065.masked(e.getValue().replace("\r\n","\n").replace("\r","\n").split("\n",-1),".py")){
    i++;Matcher m=PythonImports052.IMPORT.matcher(line);if(!m.matches())m=PythonImports052.FROM.matcher(line);
    if(m.matches()&&path.equals(resolved(paths,sources,e.getKey(),m.group(1)))){out.put(e.getKey(),i);break;}
   }
  }return out;
 }
 static List<String> related(String path,Set<String>paths,Map<String,String>sources){
  List<String> out=new ArrayList<>();for(Map.Entry<String,Integer> e:linked(path,paths,sources).entrySet()){if(out.size()>=8)break;out.add(ProjectAudit052.label(e.getKey())+":"+e.getValue()+" (jawny import)");}return out;
 }
 static boolean protectedCaller(String path,Set<String>paths,Map<String,String>sources,String project,String regular,String composed)throws Exception{
  JSONObject a=ExampleMemory059.checked(regular),b=ExampleMemory059.checked(composed);
  for(String p:linked(path,paths,sources).keySet()){
   if(DiagnosisProtocol.testFile(p))continue;String k=ExampleMemory059.digest(project+"\n"+p);
   if(a.has(k)||b.has(k))return true;
   for(String name:CodingWorkflow068.companion(p,sources.keySet()))if(paths.contains(name))return true;
   for(String q:linked(p,paths,sources).keySet())if(DiagnosisProtocol.testFile(q))return true;
  }return false;
 }
 static List<Candidate> find(String path,String source,Set<String>paths,Map<String,String>sources,String goal,List<CodingWorkflow068.Bundle> bundles)throws Exception{
  List<Candidate> found=new ArrayList<>();
  if(!path.endsWith(".py")||bundles.isEmpty())return found;
  List<double[]> examples=new ArrayList<>();for(CodingWorkflow068.Bundle b:bundles){if(b.numericRows==null||b.numericRows.isEmpty()||b.composed)return found;examples.addAll(b.numericRows);}
  if(!ExampleRepair059.diverse(examples.toArray(new double[0][])))return found;
  List<String> rows;FunctionProbe059.Function f;
  try{rows=HelperComposition066.rows(source);if(rows.size()!=2)return found;f=new FunctionProbe059.Function(String.join("\n",rows),false);if(f.fallback!=null||!BranchGuard066.validTokens(f.expression.tokens,new HashSet<>(f.params),false))return found;}catch(Exception e){return found;}
  Set<String> terms=DiagnosisEvidence065.tokens(f.name);terms.addAll(DiagnosisProtocol.keywords(goal));String alias="bob_local_rule";
  if(f.params.contains(alias)||f.name.equals(alias))return found;
  String[] lines=source.split("(?<=\\n)",-1);int at=-1,ret=-1;Matcher target=null;
  for(int i=0;i<lines.length;i++){
   if(lines[i].replaceAll("[\\r\\n]+$","").equals(rows.get(0))){if(at>=0)return found;at=i;}
   Matcher m=HelperComposition066.RET.matcher(lines[i]);if(m.matches()){if(ret>=0)return found;ret=i;target=m;}
  }
  if(at<0||ret<=at)return found;
  for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){
   String helper=e.getKey();if(helper.equals(path)||DiagnosisProtocol.testFile(helper)||!helper.endsWith(".py"))continue;
   try{
    List<String> hr=HelperComposition066.rows(e.getValue());if(hr.size()!=2)continue;
    FunctionProbe059.Function g=new FunctionProbe059.Function(String.join("\n",hr),false);
    Set<String> names=DiagnosisEvidence065.tokens(g.name);names.retainAll(terms);
    if(g.fallback!=null||!f.params.equals(g.params)||!f.types.equals(g.types)||!Objects.equals(f.ret,g.ret)||names.isEmpty()||!BranchGuard066.validTokens(g.expression.tokens,new HashSet<>(g.params),false))continue;
    String module=helper.substring(0,helper.length()-3).replace('/','.');if(module.startsWith("src."))module=module.substring(4);
    if(!HelperComposition066.modulePath(module,paths,sources).equals(helper))continue;
    String[] changed=lines.clone();changed[ret]=target.group(1)+alias+"("+String.join(", ",f.params)+")"+target.group(3);
    String newline=lines[at].endsWith("\r\n")?"\r\n":"\n";
    changed[at]="from "+module+" import "+g.name+" as "+alias+newline+changed[at];
    String next=String.join("",changed);HelperComposition066.Composition comp=HelperComposition066.compose(path,paths,sources,Collections.singletonMap(path,next));
    if(!comp.used.equals(Collections.singleton(helper)))continue;
    boolean all=true;for(CodingWorkflow068.Bundle b:bundles){List<String> got=b.evaluate.run(comp.source);if(got.size()!=b.baseline.size()||Collections.frequency(got,"pass")!=got.size())all=false;}
    if(all)found.add(new Candidate(helper,g.name,next));
   }catch(Exception ignored){}
  }return found;
 }
}
