package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Evidence-first local workflow. Host supplies already-routed goal and local snapshots. */
final class CodingWorkflow068{
 static final String STALE="Projekt, dowody lub testy zmieniły się podczas pracy. Ponów diagnozę.",HOLD="Nie potwierdziłem bezpiecznego planu lokalnej naprawy. Nie zmieniłem projektu.",BUSY="Najpierw zakończ poprzednią propozycję.";
 static void need(boolean b)throws IOException{if(!b)throw new IOException(HOLD);}
 interface CsvReader{String read(String path)throws Exception;} // null only for verified absent file
 interface Evaluate{List<String> run(String body)throws Exception;}
 interface Propose{String run()throws Exception;}
 static class Bundle{
  String kind,label;List<String> baseline;Evaluate evaluate;Propose propose;List<double[]> numericRows;boolean composed;
  Bundle(String k,String l,List<String>b,Evaluate e,Propose p){kind=k;label=l;baseline=b;evaluate=e;propose=p;}
  String report(){return kind+" "+label+": "+Collections.frequency(baseline,"pass")+"/"+baseline.size()+" zaliczone; niepotwierdzone "+Collections.frequency(baseline,"unknown")+".";}
 }
 static List<String> names(String text,String ext){
  Matcher m=Pattern.compile("(?i)(?<![\\w/])([A-Za-z0-9_./-]{1,140}\\.(?:"+ext+"))(?![\\w]|\\.[A-Za-z0-9])").matcher(text);Set<String> out=new LinkedHashSet<>();while(m.find())out.add(m.group(1));return new ArrayList<>(out);
 }
 static List<String> companion(String path,Set<String> paths){
  String stem=path.substring(0,path.lastIndexOf('.'));List<String> out=new ArrayList<>(Arrays.asList(path+".cases.csv"));boolean multi=false;
  for(String p:paths)if(!p.equals(path)&&p.substring(0,p.lastIndexOf('.')).equals(stem))multi=true;
  if(!multi){out.add(stem+".cases.csv");int i=stem.lastIndexOf('/');out.add((i<0?"":stem.substring(0,i+1))+"tests/"+stem.substring(i+1)+".cases.csv");}
  return out;
 }
 static Bundle numericBundle(String path,String source,List<double[]> rows,String label,String project,String stored)throws Exception{
  Evaluate check=body->{FunctionProbe059.Function f=new FunctionProbe059.Function(body,path.endsWith(".gd"));List<String> out=new ArrayList<>();
   for(double[] row:rows)try{out.add(Math.abs(f.call(row)-row[row.length-1])<=1e-8?"pass":"fail");}catch(FunctionProbe059.ZeroDivisor e){out.add("fail");}catch(Exception e){out.add("unknown");}return out;};
  Propose propose=()->{String raw=stored;if(raw==null){if(rows.size()<3||rows.size()>12)return null;raw=ExampleMemory059.apply("{}",project,new ExampleMemory059.Request("save",path,rows.toArray(new double[0][])),path,source).updated;if(raw==null)return null;}return ExampleRepair059.plan(raw,project,path,source).proposal;};
  Bundle b=new Bundle("Próby liczbowe",label,check.run(source),check,propose);b.numericRows=rows;return b;
 }
 static Bundle typedBundle(String path,String source,String csv,String label,String project,String inv)throws Exception{
  Evaluate check=body->TypedFunctionCases067.results(path,body,csv);
  return new Bundle("Próby tekstów i warunków",label,check.run(source),check,()->TypedConditionRepair067.scan("Napraw warunki funkcji w pliku "+path+" z testami z pliku evidence.csv",source,csv,project,inv).next);
 }
 static List<Bundle> bundles(String path,String source,Map<String,String> csvs,String raw,String project,String inventory,List<String> unknown,Map<String,String> sources,Set<String> paths)throws Exception{
  String numericSource=source;
  if(path.endsWith(".py"))try{new FunctionProbe059.Function(source,false);}catch(Exception e){try{numericSource=HelperComposition066.compose(path,paths,sources,Collections.emptyMap()).source;}catch(Exception ignored){}}
  List<Bundle> out=new ArrayList<>();JSONObject memory=ExampleMemory059.checked(raw);String k=ExampleMemory059.digest(project+"\n"+path);
  if(memory.has(k))try{
   JSONArray item=memory.getJSONArray(k);FunctionProbe059.Function f=new FunctionProbe059.Function(numericSource,path.endsWith(".gd"));need(item.getString(0).equals(ExampleMemory059.signature(f)));
   JSONArray saved=item.getJSONArray(1);List<double[]> rows=new ArrayList<>();for(int i=0;i<saved.length();i++){JSONArray r=saved.getJSONArray(i);double[] vals=new double[r.length()];for(int j=0;j<r.length();j++)vals[j]=Double.parseDouble(r.getString(j));rows.add(vals);}
   out.add(numericBundle(path,numericSource,rows,"zapisane w projekcie",project,raw));
  }catch(Exception e){unknown.add("zapisane próby");}
  for(Map.Entry<String,String> e:csvs.entrySet()){
   List<Bundle> accepted=new ArrayList<>();
   try{accepted.add(typedBundle(path,source,e.getValue(),e.getKey(),project,inventory));}catch(Exception x){}
   try{FunctionProbe059.Function f=new FunctionProbe059.Function(numericSource,path.endsWith(".gd"));accepted.add(numericBundle(path,numericSource,CsvFunctionTests063.cases(e.getValue(),f.params),e.getKey(),project,null));}catch(Exception x){}
   if(accepted.size()==1)out.add(accepted.get(0));else unknown.add(e.getKey());
  }
  for(Map.Entry<String,String> e:sources.entrySet())try{
   List<List<Object>> rows=LiteralTestEvidence068.extract(path,source,e.getKey(),e.getValue());if(rows==null)continue;
   boolean allNumeric=true;for(List<Object> row:rows)for(Object v:row)if(!(v instanceof Number))allNumeric=false;
   if(allNumeric){List<double[]> values=new ArrayList<>();for(List<Object> row:rows){double[] v=new double[row.size()];for(int i=0;i<row.size();i++)v[i]=((Number)row.get(i)).doubleValue();values.add(v);}out.add(numericBundle(path,numericSource,values,e.getKey(),project,null));}
   else{TypedFunctionCases067.Function f=new TypedFunctionCases067.Function(path,source);out.add(typedBundle(path,source,LiteralTestEvidence068.typedCsv(f.params,rows),e.getKey(),project,inventory));}
  }catch(Exception e1){unknown.add(e.getKey());}
  if(!numericSource.equals(source))for(Bundle bundle:out)if(bundle.numericRows!=null){bundle.composed=true;bundle.propose=()->null;}
  return out;
 }
 static class Syntax{String text;boolean valid;Syntax(String t,boolean v){text=t;valid=v;}}
 static Syntax syntax(String path,String source){
  if(path.endsWith(".py")){
   try{PythonLocalImport064.check(source);return new Syntax("Ograniczona kontrola składni Python bez wykrytego błędu.",true);}catch(Exception e){return new Syntax("Ograniczona kontrola Python nie potwierdziła poprawnej składni.",false);}
  }
  if(path.endsWith(".gd")){String issue=GdscriptGuard049.issue(source);return issue==null?new Syntax("Ograniczona kontrola GDScript bez wykrytego błędu.",true):new Syntax("Ograniczona kontrola GDScript: "+issue,false);}
  return new Syntax("Brak lokalnego parsera w tym trybie.",false);
 }
 static class Failing{String path;List<Bundle> tests;Failing(String p,List<Bundle>b){path=p;tests=b;}}
 static class Result{String answer,path,source,next,marker;int evidenceCount;Result(String a,String p,String s,String n,String m){answer=a;path=p;source=s;next=n;marker=m;}Result evidence(int n){evidenceCount=n;return this;}}
 static Result scan(String goal,boolean allowProposal,List<String> inventory,Map<String,String> sources,CsvReader csv,String raw,String project,String composed)throws Exception{
  need(goal!=null&&goal.length()>0&&goal.length()<=1000&&sources.size()>0&&sources.size()<=60);String inv=ExampleMemory059.digest(String.join("\n",inventory));ExampleMemory059.checked(raw);int bytes=0;
  for(String body:sources.values()){bytes+=body.getBytes(java.nio.charset.StandardCharsets.UTF_8).length;need(bytes<=2000000);}
  DiagnosisProtocol.Scan rank=DiagnosisProtocol.rank(new JSONArray(sources.keySet()),sources::get,goal);
  List<String> explicit=names(goal,"py|gd"),csvNamed=names(goal,"csv"),selected=new ArrayList<>();need(explicit.size()<=1&&csvNamed.size()<=1);boolean strong=false;for(DiagnosisProtocol.Candidate c:rank.candidates)if(c.score>=5)strong=true;int relevant=0;for(DiagnosisProtocol.Candidate c:rank.candidates)if(c.score>=(strong?5:1))relevant++;boolean limited=explicit.isEmpty()&&(rank.skipped>0||relevant>6);
  if(!explicit.isEmpty()){String p=explicit.get(0);need(sources.containsKey(p)&&!DiagnosisProtocol.testFile(p));selected.add(p);}
  else{for(DiagnosisProtocol.Candidate c:rank.candidates)if(c.score>=(strong?5:1)&&selected.size()<6)selected.add(c.path);if(selected.isEmpty()){List<String> eligible=new ArrayList<>();for(String p:sources.keySet())if(!DiagnosisProtocol.testFile(p))eligible.add(p);if(eligible.size()==1)selected.add(eligible.get(0));}}
  need(csvNamed.isEmpty()||selected.size()==1);
  List<String> report=new ArrayList<>();report.add("Plan lokalny: sprawdziłem spis ("+sources.size()+" źródeł Python/GDScript), dopasowałem "+selected.size()+" możliwych plików do celu.");
  if(selected.isEmpty()){report.add("Nie znalazłem powiązania z jednym źródłem. Opisz, co miało się wydarzyć. Bez zmian.");return new Result(String.join("\n",report),null,null,null,null);}
  List<Failing> failures=new ArrayList<>();int evidenceCount=0;boolean uncertain=limited;if(limited)report.add("Zakres powiązania źródeł jest ograniczony; nie przygotuję zapisu na tej podstawie.");Map<String,Map<String,String>> captured=new LinkedHashMap<>();
  for(String p:selected){
   String source=sources.get(p);Syntax syn=syntax(p,source);report.add(ProjectAudit052.label(p)+": "+syn.text);if(!syn.valid)uncertain=true;
   Map<String,String> cases=new LinkedHashMap<>();for(String name:csvNamed.isEmpty()?companion(p,sources.keySet()):csvNamed){String body=csv.read(name);if(body==null){need(csvNamed.isEmpty());continue;}bytes+=body.getBytes(java.nio.charset.StandardCharsets.UTF_8).length;need(bytes<=2000000);cases.put(name,body);}
   captured.put(p,cases);List<String> unknown=new ArrayList<>();List<Bundle> bs=bundles(p,source,cases,raw,project,inv,unknown,sources,new TreeSet<>(inventory));evidenceCount+=bs.size()+unknown.size();
   if(bs.isEmpty())report.add("Brak powiązanych, obsługiwanych prób.");
   if(!unknown.isEmpty()){report.add("Niepotwierdzone źródło prób: "+String.join(", ",unknown)+".");uncertain=true;}
   boolean fail=false;for(Bundle b:bs){report.add(b.report());if(b.baseline.contains("unknown"))uncertain=true;if(b.baseline.contains("fail"))fail=true;}
   if(fail)failures.add(new Failing(p,bs));
  }
  List<CodingReuse068.Candidate> reusable=new ArrayList<>();
  if(failures.size()==1&&!uncertain){
   Failing first=failures.get(0);Set<String> paths=new TreeSet<>(inventory);
   reusable=CodingReuse068.find(first.path,sources.get(first.path),paths,sources,goal,first.tests);
   List<String> related=CodingReuse068.related(first.path,paths,sources);if(!related.isEmpty())report.add("Powiązane miejsca: "+String.join(", ",related)+". Nie potwierdziłem działania wszystkich wywołań.");
   if(reusable.size()==1){
    CodingReuse068.Candidate reuse=reusable.get(0);report.add("Znalazłem istniejącą funkcję "+reuse.name+" w "+ProjectAudit052.label(reuse.path)+", która spełnia wszystkie odczytane próby celu.");
    if(CodingReuse068.protectedCaller(first.path,paths,sources,project,raw,composed)){report.add("Powiązany plik ma własne próby. Nie potwierdziłem ich po delegacji; nie przygotuję zmiany.");return new Result(String.join("\n",report),null,null,null,null).evidence(evidenceCount);}
    report.add(allowProposal?"Użyję jej zamiast powielać obliczenia.":"Można jej użyć zamiast powielać obliczenia; bez propozycji zapisu.");
   }else if(reusable.size()>1)report.add("Kilka istniejących funkcji spełnia te same próby. Nie wybiorę jednej bez dodatkowego dowodu.");
  }
  if(!allowProposal){report.add("Zakończyłem analizę bez przygotowania zapisu. Nie uruchamiałem projektu.");return new Result(String.join("\n",report),null,null,null,null).evidence(evidenceCount);}
  if(failures.size()!=1||uncertain){report.add("Brak jednego potwierdzonego miejsca naprawy. Nie zmieniam niczego w ciemno.");return new Result(String.join("\n",report),null,null,null,null).evidence(evidenceCount);}
  Failing chosen=failures.get(0);Set<String> options=new LinkedHashSet<>();
  if(reusable.size()>1){report.add("Bez zmian.");return new Result(String.join("\n",report),null,null,null,null).evidence(evidenceCount);}
  if(reusable.size()==1)options.add(reusable.get(0).next);
  for(Bundle b:reusable.isEmpty()?chosen.tests:Collections.<Bundle>emptyList())if(b.baseline.contains("fail"))try{String n=b.propose.run();if(n!=null)options.add(n);}catch(Exception e){}
  List<String> verified=new ArrayList<>();
  for(String option:options)try{if(!syntax(chosen.path,option).valid)continue;String evaluated=option;if(!reusable.isEmpty()){HelperComposition066.Composition comp=HelperComposition066.compose(chosen.path,new TreeSet<>(inventory),sources,Collections.singletonMap(chosen.path,option));if(!comp.used.equals(Collections.singleton(reusable.get(0).path)))continue;evaluated=comp.source;}boolean all=true;for(Bundle b:chosen.tests){List<String> check=b.evaluate.run(evaluated);if(check.size()!=b.baseline.size()||Collections.frequency(check,"pass")!=check.size())all=false;}if(all)verified.add(option);}catch(Exception e){}
  if(verified.size()!=1){report.add("Próbowałem bezpiecznych zmian. Nie znalazłem jednej spełniającej wszystkie próbki. Bez zmian.");return new Result(String.join("\n",report),null,null,null,null).evidence(evidenceCount);}
  String next=verified.get(0);int passed=0,count=0;for(Bundle b:chosen.tests){passed+=Collections.frequency(b.baseline,"pass");count+=b.baseline.size();}
  StringBuilder marks=new StringBuilder();for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet())marks.append(e.getKey()).append("\n").append(ExampleMemory059.digest(e.getValue())).append("\n");
  for(Map.Entry<String,Map<String,String>> e:captured.entrySet())for(Map.Entry<String,String> c:e.getValue().entrySet())marks.append(e.getKey()).append(":").append(c.getKey()).append("\n").append(ExampleMemory059.digest(c.getValue())).append("\n");
  String marker=ExampleMemory059.digest(project+"\n"+goal+"\n"+inv+"\n"+ExampleMemory059.digest(raw)+"\n"+(reusable.isEmpty()?"":ExampleMemory059.digest(composed))+"\n"+marks+"\n"+chosen.path+"\n"+ExampleMemory059.digest(next));
  report.add("Zweryfikowałem jedną propozycję dla "+ProjectAudit052.label(chosen.path)+": przed "+passed+"/"+count+", po "+count+"/"+count+". Wcześniej zaliczone próby zachowane. Przejrzyj i zatwierdź zapis. Nie uruchamiałem projektu.");
  return new Result(String.join("\n",report),chosen.path,sources.get(chosen.path),next,marker).evidence(evidenceCount);
 }
}
