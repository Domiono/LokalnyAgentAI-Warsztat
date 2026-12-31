package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Existing import module and missing named function: exact moved symbol only. */
final class CodingSymbol068{
 static final String ID=PythonLocalImport064.ID,HOLD="Nie potwierdziłem jednego bezpiecznego przeniesienia symbolu. Nie zmieniłem projektu.";
 static final Pattern SIMPLE_DEF=Pattern.compile("def ("+ID+")\\s*\\(\\s*((?:"+ID+"(?:\\s*,\\s*"+ID+")*\\s*,?)?)\\s*\\)\\s*:");
 static final Set<String> KEYWORDS=new HashSet<>(Arrays.asList("False","None","True","and","as","assert","async","await","break","class","continue","def","del","elif","else","except","finally","for","from","global","if","import","in","is","lambda","nonlocal","not","or","pass","raise","return","try","while","with","yield"));
 static Set<String> exports(String source){
  try{
   PythonLocalImport064.check(source);Set<String> found=new TreeSet<>();
   // Lexical proof must not silently skip orphan indentation or empty function bodies.
   boolean inDef=false,body=false;for(String raw:source.replace("\r\n","\n").split("\n",-1)){
    if(raw.trim().isEmpty()||raw.trim().startsWith("#"))continue;
    if(raw.indexOf('\t')>=0)return null;
    if(raw.startsWith(" ")){if(!inDef)return null;body=true;continue;}
    if(inDef&&!body)return null;inDef=raw.startsWith("def ");body=false;
   }
   if(inDef&&!body)return null;
   for(PythonCallAudit064.Row row:PythonCallAudit064.logical(source)){
    if(row.text.equals("pass"))continue;
    Matcher m=SIMPLE_DEF.matcher(row.text);if(!m.matches()||m.group(1).startsWith("__")||KEYWORDS.contains(m.group(1))||!found.add(m.group(1)))return null;
    List<String> args=PythonCallAudit064.split(m.group(2));if(args==null||new HashSet<>(args).size()!=args.size()||args.stream().anyMatch(KEYWORDS::contains))return null;
   }
   return found;
  }catch(Exception e){return null;}
 }
 static String resolved(Set<String>paths,Map<String,String>sources,String p,String mod){
  String[] r=ProjectImportAudit065.resolve(paths,p,mod);if(!"found".equals(r[0]))return null;String t=r[1];if(sources.containsKey(t))return t;if(sources.containsKey(t+".py"))return t+".py";if(sources.containsKey(t+"/__init__.py"))return t+"/__init__.py";return null;
 }
 static class Fault{final CodingStructure068.Edge edge;final String name,parent,mod;final int start,end;Fault(CodingStructure068.Edge e,String n,String p,Matcher m){edge=e;name=n;parent=p;mod=m.group(1);start=m.start(1);end=m.end(1);}}
 static CodingStructure068.Result scan(String goal,Set<String> paths,Map<String,String> sources,String project,List<CodingStructure068.Edge>links,boolean allow,boolean uncertain,String prefix)throws Exception{
  List<Fault> faults=new ArrayList<>();
  for(CodingStructure068.Edge e:links){
   String q=e.to,p=e.from;if(p.equals(q)||!q.endsWith(".py")||q.endsWith("/__init__.py"))continue;
   String parent=PythonImports052.parent(q);if(parent.isEmpty()||!sources.containsKey(parent+"/__init__.py"))continue;
   String[] raw=sources.get(p).replace("\r\n","\n").replace("\r","\n").split("\n",-1);
   if(e.line>raw.length)continue;
   Matcher m=PackageImportRepair066.DECL.matcher(raw[e.line-1]);if(!m.matches()||m.group(2).contains(","))continue;
   String name=m.group(2).split(" as ")[0].trim();Set<String> names=exports(sources.get(q));
   if(names!=null&&!names.contains(name))faults.add(new Fault(e,name,parent,m));
  }
  if(faults.isEmpty())return null;
  StringBuilder out=new StringBuilder(prefix);
  for(Fault f:faults.subList(0,Math.min(8,faults.size())))out.append("\n").append(ProjectAudit052.label(f.edge.from)).append(":").append(f.edge.line).append(" — moduł ").append(ProjectAudit052.label(f.edge.to)).append(" istnieje, ale w jego prostych jawnych definicjach brak funkcji ").append(f.name).append(".");
  CodingStructure068.Result held=new CodingStructure068.Result(out+"\n"+HOLD,null);
  if(!allow||uncertain||faults.size()!=1)return held;
  Fault f=faults.get(0);String p=f.edge.from,q=f.edge.to,init=f.parent+"/__init__.py";
  if(links.stream().noneMatch(e->e.to.equals(p)&&!e.from.equals(e.to)))return held;
  Set<String> initExports=exports(sources.get(init));if(initExports==null||!initExports.isEmpty())return held;
  String candidate=null;
  for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){
   String t=e.getKey();if(t.equals(p)||t.equals(q)||t.equals(init)||!PythonImports052.parent(t).equals(f.parent))continue;
   if(!t.substring(t.lastIndexOf('/')+1).matches(ID+"\\.py"))return held;
   Set<String> names=exports(e.getValue());if(names==null)return held;
   if(names.contains(f.name)){if(candidate!=null)return held;for(String x:paths)if(x.startsWith(t.substring(0,t.length()-3)+"/"))return held;candidate=t;}
  }
  if(candidate==null)return held;
  try{
   String source=sources.get(p);PythonLocalImport064.check(source);
   int mentions=0;boolean actual=false;for(PythonCallAudit064.Row row:PythonCallAudit064.logical(source))if(row.text.startsWith("from "+f.mod+" import ")){mentions++;if(row.line==f.edge.line)actual=true;}
   if(mentions!=1||!actual)return held;
   String nextModule=f.mod.substring(0,f.mod.lastIndexOf('.')+1)+candidate.substring(candidate.lastIndexOf('/')+1,candidate.length()-3);
   if(!candidate.equals(resolved(paths,sources,p,nextModule)))return held;
   String[] lines=source.split("(?<=\\n)",-1);String line=lines[f.edge.line-1];lines[f.edge.line-1]=line.substring(0,f.start)+nextModule+line.substring(f.end);
   String next=String.join("",lines);PythonLocalImport064.check(next);
   JSONObject marks=new JSONObject();for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet())marks.put(e.getKey(),ExampleMemory059.digest(e.getValue()));
   String marker=new JSONObject().put("kind","symbol068").put("goal",goal).put("project",project).put("inventory",ExampleMemory059.digest(new JSONArray(new TreeSet<>(paths)).toString())).put("files",marks).put("path",p).put("new",ExampleMemory059.digest(next)).toString();
   String answer=out+"\nJedyna jawna definicja tej funkcji w prostych plikach pakietu jest w "+ProjectAudit052.label(candidate)+". Proponuję przenieść wyłącznie import "+f.mod+" → "+nextModule+"; nazwa funkcji i alias pozostają bez zmian. Kontrola leksykalna Android; działania nie uruchamiałem. Zatwierdź zapis.";
   return new CodingStructure068.Result(answer,new PackageImportRepair066.Result(answer,p,next,marker));
  }catch(Exception e){return held;}
 }
}
