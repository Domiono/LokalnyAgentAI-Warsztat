package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.io.IOException;
import org.json.*;
final class HelperComposition066{
 static final String KEY="composed_math_cases066",BAD="Nie potwierdziłem obsługiwanej lokalnej kompozycji funkcji. Potrzebuję jednego prostego return i 1–2 jawnych lokalnych importów funkcji. Nie uruchomiłem projektu.",STALE="Projekt, wywołania, pliki pomocnicze lub zapisane próby zmieniły się podczas kontroli. Ponów polecenie.",HOLD="Nie potwierdziłem jednej poprawki całego wywołania bez utraty zapisanych prób. Nie zmieniłem projektu.";
 static final String ID="[A-Za-z_][A-Za-z0-9_]{0,47}";
 static final Pattern IMP=Pattern.compile("from ("+ID+"(?:\\."+ID+")*) import ("+ID+")(?: as ("+ID+"))?(?: *#.*)?"),RET=Pattern.compile("([ \\t]+return[ \\t]+)(.+?)([ \\t]*\\r?\\n?)"),COMMAND=Pattern.compile("(?iu)\\btesty wywo(?:łań|lan|łan)\\b");
 static ExampleMemory059.Request request(String text){
  Matcher m=COMMAND.matcher(text);if(!m.find())return null;
  ExampleMemory059.Request r=ExampleMemory059.request(m.replaceFirst("testy funkcji"));
  if(r==null)return null;return Arrays.asList("save","run","show","drop","help").contains(r.mode)?r:new ExampleMemory059.Request("help",null,null);
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static String modulePath(String module,Set<String>paths,Map<String,String> sources)throws Exception{
  need(!PythonStartup062.STD.contains(module.split("\\.")[0]));String relative=module.replace('.','/');List<String> options=new ArrayList<>();
  for(String base:Arrays.asList("","src/")){
   String p=base+relative+".py";if(!paths.contains(p))continue;
   String parent=PythonImports052.parent(p),root=base.isEmpty()?"":"src";
   while(!parent.equals(root)){
    String init=sources.get(parent+"/__init__.py");need(init!=null);
    for(String line:init.split("\\R",-1))need(line.trim().isEmpty()||line.trim().startsWith("#"));
    parent=PythonImports052.parent(parent);
   }
   for(String path:paths)need(!path.startsWith(p.substring(0,p.length()-3)+"/"));
   options.add(p);
  }
  need(options.size()==1);return options.get(0);
 }
 static List<String> rows(String source)throws Exception{
  PythonLocalImport064.check(source);List<String> out=new ArrayList<>();
  for(String line:source.split("\\r?\\n",-1))if(!line.trim().isEmpty()&&!line.trim().startsWith("#"))out.add(line);
  return out;
 }
 static class Helper{final String path;final List<String>params,expression;Helper(String p,List<String>a,List<String>e){path=p;params=a;expression=e;}}
 static class Composition{final String source;final Set<String> used;Composition(String s,Set<String> u){source=s;used=u;}}
 static Composition compose(String entry,Set<String>paths,Map<String,String> sources,Map<String,String> overlay)throws Exception{
  String original=overlay.getOrDefault(entry,sources.get(entry));need(original!=null);List<String> rows=rows(original);
  need(rows.size()==3||rows.size()==4);
  String header=rows.get(rows.size()-2),body=rows.get(rows.size()-1);
  FunctionProbe059.Function f=new FunctionProbe059.Function(header+"\n"+body,false);need(f.fallback==null);
  Map<String,Helper> helpers=new HashMap<>();Set<String> targets=new HashSet<>();
  for(int j=0;j<rows.size()-2;j++){
   Matcher m=IMP.matcher(rows.get(j));need(m.matches());String alias=m.group(3)==null?m.group(2):m.group(3),path=modulePath(m.group(1),paths,sources);
   need(!entry.equals(path)&&!helpers.containsKey(alias)&&!f.params.contains(alias)&&targets.add(path));
   String helperSource=overlay.getOrDefault(path,sources.get(path));need(helperSource!=null);List<String> hs=rows(helperSource);need(hs.size()==2);
   FunctionProbe059.Function h=new FunctionProbe059.Function(String.join("\n",hs),false);
   need(h.name.equals(m.group(2))&&h.fallback==null&&BranchGuard066.validTokens(h.expression.tokens,new HashSet<>(h.params),false));
   helpers.put(alias,new Helper(path,h.params,h.expression.tokens));
  }
  List<String> tokens=f.expression.tokens,out=new ArrayList<>();Set<String> used=new TreeSet<>(),params=new HashSet<>(f.params);int i=0;
  while(i<tokens.size()){
   String t=tokens.get(i++);Helper h=helpers.get(t);if(h==null){out.add(t);continue;}
   need(i<tokens.size()&&tokens.get(i).equals("("));i++;Map<String,List<String>> env=new HashMap<>();
   for(int j=0;j<h.params.size();j++){
    if(j>0){need(i<tokens.size()&&tokens.get(i).equals(","));i++;}
    need(i<tokens.size());String arg=tokens.get(i++);List<String> parts=new ArrayList<>();parts.add(arg);
    if(arg.equals("-")){need(i<tokens.size()&&Character.isDigit(tokens.get(i).charAt(0)));parts.add(tokens.get(i++));}
    else need(params.contains(arg)||Character.isDigit(arg.charAt(0)));
    need(BranchGuard066.validTokens(parts,params,false));if(!params.contains(arg))need(Math.abs(Double.parseDouble(String.join("",parts)))<=1e12);env.put(h.params.get(j),parts);
   }
   need(i<tokens.size()&&tokens.get(i).equals(")"));i++;out.add("(");
   for(String v:h.expression){if(env.containsKey(v)){out.add("(");out.addAll(env.get(v));out.add(")");}else out.add(v);}
   out.add(")");used.add(h.path);need(out.size()<=100);
  }
  need(out.size()<=100&&!used.isEmpty()&&BranchGuard066.validTokens(out,params,false));
  String synthetic=header+"\n    return "+String.join(" ",out)+"\n";
  new FunctionProbe059.Function(synthetic,false);
  return new Composition(synthetic,used);
 }
 static ExampleMemory059.Result metrics(String raw,String project,String p,String s)throws Exception{
  ExampleMemory059.Result r=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("patch",p,null),p,s);need(r.count>0);return r;
 }
 static List<String> edits(String source)throws Exception{
  String[] rows=source.split("(?<=\\n)",-1);int found=-1;Matcher at=null;
  for(int i=0;i<rows.length;i++){Matcher m=RET.matcher(rows[i]);if(m.matches()){need(found<0);found=i;at=m;}}
  need(found>=0);List<String> out=new ArrayList<>();String old=rows[found];
  for(String expr:ExampleRepair059.candidates(at.group(2))){rows[found]=at.group(1)+expr+at.group(3);out.add(String.join("",rows));}
  rows[found]=old;return out;
 }
 static class Baseline{final ExampleMemory059.Result stats;final Set<String>used;Baseline(ExampleMemory059.Result s,Set<String>u){stats=s;used=u;}}
 static class Result{final String answer,path,next,marker;Result(String a,String p,String n,String m){answer=a;path=p;next=n;marker=m;}}
 static class Winner{final String p,next;final ExampleMemory059.Result helper;Winner(String p,String n,ExampleMemory059.Result h){this.p=p;next=n;helper=h;}}
 static Result scan(Set<String> paths,Map<String,String> sources,String raw,String regular,String project,String task)throws Exception{
  JSONObject data=ExampleMemory059.checked(raw);if(data.length()==0)return null;JSONObject reg=ExampleMemory059.checked(regular);
  List<String> selected=new ArrayList<>();for(String p:new TreeSet<>(sources.keySet()))if(FunctionProbe059.safe(p)&&data.has(ExampleMemory059.digest(project+"\n"+p)))selected.add(p);
  if(selected.size()>12)return null;
  DiagnosisProtocol.Scan rank=DiagnosisProtocol.rank(new JSONArray(sources.keySet()),sources::get,task);if(rank.skipped>0)return null;
  Set<String> terms=new HashSet<>(DiagnosisProtocol.keywords(task));Map<String,DiagnosisProtocol.Candidate> ranked=new HashMap<>();for(DiagnosisProtocol.Candidate c:rank.candidates)ranked.put(c.path,c);
  Map<String,Baseline> baseline=new TreeMap<>();List<String> related=new ArrayList<>();boolean unverified=false,relatedUnknown=false;
  for(String p:selected){
   Set<String> matched=new HashSet<>();for(String line:DiagnosisEvidence065.masked(sources.get(p).replace("\r\n","\n").replace("\r","\n").split("\n",-1),".py")){Set<String> m=DiagnosisEvidence065.tokens(line);m.retainAll(terms);matched.addAll(m);}
   DiagnosisProtocol.Candidate c=ranked.get(p);boolean relevant=!matched.isEmpty()||c!=null&&c.exam.dependencies.length()>0;
   try{Composition comp=compose(p,paths,sources,Collections.emptyMap());ExampleMemory059.Result a=metrics(raw,project,p,comp.source);baseline.put(p,new Baseline(a,comp.used));if(relevant&&a.passed<a.count)related.add(p);}catch(Exception e){unverified=true;relatedUnknown|=relevant;}
  }
  if(related.isEmpty()&&!relatedUnknown)return null;if(relatedUnknown||related.size()!=1||unverified)return new Result(HOLD,null,null,null);
  String entry=related.get(0);Baseline current=baseline.get(entry);JSONArray recorded=data.getJSONArray(ExampleMemory059.digest(project+"\n"+entry)).getJSONArray(1);double[][] tests=new double[recorded.length()][];
  for(int i=0;i<tests.length;i++)tests[i]=ExampleMemory059.numbers(recorded.getJSONArray(i));
  if(!ExampleRepair059.diverse(tests))return new Result("Potrzebuję co najmniej trzech zróżnicowanych oczekiwanych wyników wywołania.",null,null,null);
  List<Winner>winners=new ArrayList<>();int n=0;
  for(String helper:current.used){
   String original=sources.get(helper);boolean tested=reg.has(ExampleMemory059.digest(project+"\n"+helper));List<String> edits;
   try{edits=edits(original);}catch(Exception e){continue;}
   for(String next:edits){
    if(++n>64)return new Result(HOLD,null,null,null);
    try{
     ExampleMemory059.Result h=tested?metrics(regular,project,helper,next):null;if(h!=null&&h.passed!=h.count)continue;
     Map<String,String> overlay=Collections.singletonMap(helper,next);boolean good=true;
     for(Map.Entry<String,Baseline> e:baseline.entrySet()){
      String p=e.getKey();ExampleMemory059.Result before=e.getValue().stats,after=metrics(raw,project,p,compose(p,paths,sources,overlay).source);
      if(after.count!=before.count||(before.mask&~after.mask)!=0||p.equals(entry)&&after.passed!=after.count){good=false;break;}
     }
     if(good)winners.add(new Winner(helper,next,h));
    }catch(Exception ignored){}
   }
  }
  if(winners.size()!=1)return new Result(HOLD,null,null,null);
  Winner w=winners.get(0);JSONObject marks=new JSONObject();for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet())marks.put(e.getKey(),ExampleMemory059.digest(e.getValue()));
  String marker=new JSONObject().put("project",project).put("task",task).put("entry",entry).put("helper",w.p).put("files",marks).put("inventory",ExampleMemory059.digest(new JSONArray(new TreeSet<>(paths)).toString())).put("composed",ExampleMemory059.digest(raw)).put("regular",ExampleMemory059.digest(regular)).put("new",ExampleMemory059.digest(w.next)).toString();
  String extra=w.helper==null?" Brak osobnych zapisanych prób pliku pomocniczego.":" Próby samego pliku pomocniczego po zmianie "+w.helper.passed+"/"+w.helper.count+".";
  return new Result("Wywołanie "+ProjectAudit052.label(entry)+": przed "+current.stats.passed+"/"+current.stats.count+", po propozycji "+current.stats.count+"/"+current.stats.count+". Jedyna poprawka w "+ProjectAudit052.label(w.p)+"."+extra+" Nie utraciłem żadnej zaliczonej zapisanej próby pozostałych wywołań. Zatwierdź zapis; projektu nie uruchomiłem. Android: ograniczona kontrola strukturalna, nie pełny parser.",w.p,w.next,marker);
 }
}
