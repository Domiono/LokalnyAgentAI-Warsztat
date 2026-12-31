package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Evidence-only local dependency graph, reuses existing rank and package repair. */
final class CodingStructure068{
 static final String STOP="Zatrzymałem analizę powiązanych plików. Niczego nie zapisałem.";
 static class Edge{final String from,to;final int line;Edge(String f,int i,String t){from=f;line=i;to=t;}}
 static class Result{final String answer,path,next,marker;Result(String a,PackageImportRepair066.Result r){answer=a;path=r==null?null:r.path;next=r==null?null:r.next;marker=r==null?null:r.marker;}}
 static Result scan(String goal,Set<String>paths,Map<String,String>sources,String project,boolean allow)throws Exception{
  if(sources.size()<3||sources.size()>48||sources.keySet().stream().filter(p->!DiagnosisProtocol.testFile(p)).count()>8)return null;
  DiagnosisProtocol.Scan rank=DiagnosisProtocol.rank(new JSONArray(new TreeSet<>(sources.keySet())),sources::get,goal);
  Set<String>reach=new TreeSet<>();for(DiagnosisProtocol.Candidate c:rank.candidates)if(c.score>=5)reach.add(c.path);
  if(reach.isEmpty()||rank.skipped>0)return null;
  List<Edge> edges=new ArrayList<>(),missing=new ArrayList<>(),links=new ArrayList<>();boolean uncertain=false;
  for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){
   String p=e.getKey();if(DiagnosisProtocol.testFile(p))continue;int i=0;
   for(String line:DiagnosisEvidence065.masked(e.getValue().replace("\r\n","\n").replace("\r","\n").split("\n",-1),".py")){
    if(Pattern.compile("\\b(?:sys\\.path|__path__|__getattr__|extend_path|__import__)\\b").matcher(line).find())uncertain=true;
    i++;Matcher m=PythonImports052.IMPORT.matcher(line);if(!m.matches())m=PythonImports052.FROM.matcher(line);
    if(!m.matches()){if(line.trim().startsWith("from ")||line.trim().startsWith("import ")||line.contains("import_module("))uncertain=true;continue;}
    String[] r=ProjectImportAudit065.resolve(paths,p,m.group(1));String t=r[1];
    if("found".equals(r[0])){
     if(!sources.containsKey(t)){if(sources.containsKey(t+".py"))t+=".py";else if(sources.containsKey(t+"/__init__.py"))t+="/__init__.py";}
     if(sources.containsKey(t)&&!DiagnosisProtocol.testFile(t))edges.add(new Edge(p,i,t));
    }else if("missing".equals(r[0]))missing.add(new Edge(p,i,t));else if("ambiguous".equals(r[0]))uncertain=true;
   }
  }
  for(int n=0;n<4;n++)for(Edge e:edges)if(reach.contains(e.from)){if(!links.contains(e))links.add(e);reach.add(e.to);}
  if(links.isEmpty())return null;
  // Do not hide a concrete lexical error behind an import-only report.
  for(String p:reach)if("error".equals(PythonLexical063.scan(sources.get(p)).status))return null;
  List<Edge> relevant=new ArrayList<>();for(Edge e:missing)if(reach.contains(e.from))relevant.add(e);
  StringBuilder out=new StringBuilder("Plan lokalny: powiązałem wskazówki z opisu z "+reach.size()+" plikami Python i sprawdziłem jawne importy.");
  for(Edge e:links.subList(0,Math.min(8,links.size())))out.append("\n").append(ProjectAudit052.label(e.from)).append(":").append(e.line).append(" → ").append(ProjectAudit052.label(e.to));
  for(Edge e:relevant.subList(0,Math.min(8,relevant.size())))out.append("\n").append(ProjectAudit052.label(e.from)).append(":").append(e.line).append(" — brak ").append(ProjectAudit052.label(e.to)).append(".py lub __init__.py widocznego pakietu.");
  if(relevant.isEmpty()){
   Result symbol=CodingSymbol068.scan(goal,paths,sources,project,links,allow,uncertain||!missing.isEmpty(),out.toString());
   if(symbol!=null)return symbol;
   return new Result(out+"\nNie wykryłem brakującego modułu w tych jawnych powiązaniach. To nie wyklucza błędu wykonania. Nie uruchamiałem projektu.",null);
  }
  if(!allow||uncertain||missing.size()!=1||relevant.size()!=1||links.stream().noneMatch(e->e.to.equals(relevant.get(0).from)&&!e.from.equals(e.to)))return new Result(out+"\nNie ma jednej bezpiecznej zmiany w potwierdzonym zakresie. Nie uruchamiałem projektu i nie zmieniłem plików.",null);
  PackageImportRepair066.Result r=PackageImportRepair066.scan(paths,sources,project);
  if(r==null||r.next==null||!r.path.equals(relevant.get(0).from))return new Result(out+"\n"+PackageImportRepair066.HOLD,null);
  return new Result(out+"\n"+r.answer,r);
 }
 static JSONObject plan(String goalHash,String project,boolean allow)throws Exception{
  JSONArray steps=new JSONArray().put(new JSONObject().put("id","inspect").put("tool","coding_dependency_graph").put("args",new JSONObject().put("candidate",allow)).put("effect",allow?"local_candidate":"local_read"));
  if(allow)steps.put(new JSONObject().put("id","review").put("tool","coding_review").put("args",new JSONObject()).put("effect","review_proposal"));
  return GoalContract068.build(goalHash,project,steps,"none",2);
 }
}
