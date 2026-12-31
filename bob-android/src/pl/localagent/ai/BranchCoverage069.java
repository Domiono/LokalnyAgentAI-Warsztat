package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Two-branch coverage from explicit saved examples, no user expectation inferred. */
final class BranchCoverage069{
 static final String KEY="branch_coverage069", HOLD="Nie potwierdziłem aktualnego zestawu testów i prostej funkcji z dwiema gałęziami return. Nie zmieniłem testów ani kodu.";
 static final class Request{String path;Double value;Request(String p,Double v){path=p;value=v;}}
 static Request request(String text){
  if(text==null||text.length()>300)return null;String t=text.trim().replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  Matcher m=Pattern.compile("(?iu)(?:sprawd[źz] pokrycie (?:zapisanych )?test[oó]w|czego nie obejmuj[ąa] testy) w (?:pliku )?("+FunctionProbe059.PATH+")").matcher(t);
  if(m.matches())return new Request(m.group(1),null);
  m=Pattern.compile("dla tej nowej proby oczekuje "+FunctionProbe059.NUMBER+"[,]? zapamietaj").matcher(NaturalChat.fold(t));
  return m.matches()?new Request(null,Double.parseDouble(m.group(1).replace(',','.'))):null;
 }
 static final class Result{String answer,updated;JSONObject marker;Result(String a,String u,JSONObject m){answer=a;updated=u;marker=m;}Result(String a){this(a,null,null);}}
 static Result inspect(String raw,String project,String path,String source)throws Exception{
  if(!FunctionProbe059.safe(path)||!ProjectReadPolicy.scrub(source).equals(source))return new Result(HOLD);
  FunctionProbe059.Function f=new FunctionProbe059.Function(source,path.toLowerCase(Locale.ROOT).endsWith(".gd"));
  if(f.branchOp==null)return new Result(HOLD);
  JSONArray data=ExampleMemory059.checked(raw).getJSONArray(ExampleMemory059.digest(project+"\n"+path)),rows=data.getJSONArray(1);
  if(!ExampleMemory059.signature(f).equals(data.getString(0)))return new Result(HOLD);
  ExampleMemory059.Result proof=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("patch",path,null),path,source);
  if(proof.count!=rows.length())return new Result(HOLD);
  Set<Boolean> sides=new HashSet<>();List<double[]> examples=new ArrayList<>();
  for(int i=0;i<rows.length();i++){double[] e=ExampleMemory059.numbers(rows.getJSONArray(i));examples.add(e);sides.add(f.branchTaken(e));}
  if(sides.size()==2)return new Result("Zapisane testy obejmują 2/2 gałęzi return. To pokrycie dwóch kierunków porównania, nie całego programu.");
  if(proof.passed!=rows.length())return new Result("Zapisane testy obejmują 1/2 gałęzi return, ale część prób nie przechodzi. Najpierw rozwiąż istniejące błędy.");
  if(rows.length()>=12)return new Result("Zapisane testy obejmują 1/2 gałęzi return. Limit 12 prób jest pełny.");
  List<Integer> vals=new ArrayList<>(Arrays.asList(0,1,-1,2,-2,5,-5,10,-10,50,-50,100,-100));
  for(FunctionProbe059.Expression expr:Arrays.asList(f.branchLeft,f.branchRight))for(String tok:expr.tokens)if(tok.matches("[0-9]{1,7}")){
   int n=Integer.parseInt(tok);for(int v:new int[]{n,-n,n-1,n+1,-n-1,-n+1})if(!vals.contains(v)&&vals.size()<24)vals.add(v);
  }
  for(int x:vals)for(int y:f.params.size()==1?Collections.singletonList(0):vals){
   double[] args=f.params.size()==1?new double[]{x,0}:new double[]{x,y,0};
   boolean seen=false;for(double[] e:examples){boolean same=true;for(int j=0;j<args.length-1;j++)if(args[j]!=e[j])same=false;if(same)seen=true;}if(seen)continue;
   try{if(sides.contains(f.branchTaken(args)))continue;f.call(args);}catch(Exception bad){continue;}
   JSONArray in=new JSONArray().put(x);String label=String.valueOf(x);if(args.length==3){in.put(y);label+=" i "+y;}
   JSONObject marker=new JSONObject().put("path",path).put("source",ExampleMemory059.digest(source)).put("tests",ExampleMemory059.digest(raw)).put("args",in).put("count",rows.length());
   return new Result("Zapisane testy obejmują 1/2 gałęzi return; wszystkie dotychczasowe próby przechodzą. Brakująca gałąź: nowa próba dla "+label+". Jaki powinien być oczekiwany wynik? Napisz „Dla tej nowej próby oczekuję [liczba], zapamiętaj”. Nie wyznaczam oczekiwania z badanego kodu.",null,marker);
  }
  return new Result("Zapisane testy obejmują 1/2 gałęzi return. Nie znalazłem poprawnego przykładu w ograniczonej siatce liczb; podaj argumenty ręcznie.");
 }
 static Result propose(String raw,String project,String path,String source,JSONObject prior,double value)throws Exception{
  Result r=inspect(raw,project,path,source);
  if(r.marker==null||prior==null||!GoalContract068.canonical(r.marker).equals(GoalContract068.canonical(prior)))return new Result(HOLD);
  JSONArray a=r.marker.getJSONArray("args");double[] args=new double[a.length()+1];for(int i=0;i<a.length();i++)args[i]=a.getDouble(i);args[a.length()]=value;
  int count=r.marker.getInt("count"),mask=(1<<count)-1;
  ExampleMemory059.Result saved=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("save",path,new double[][]{args}),path,source);
  if(saved.updated==null||saved.count!=count+1)return new Result(HOLD);
  // Save-mode Result carries count/passed/lost, not a per-example mask.
  // Independently observe the candidate memory with the actual read-only
  // patch evaluator; never rely on a default mask or overwrite the old suite.
  ExampleMemory059.Result verified=ExampleMemory059.apply(saved.updated,project,new ExampleMemory059.Request("patch",path,null),path,source);
  if(verified.count!=count+1||(verified.mask&mask)!=mask)return new Result(HOLD);
  Result again=inspect(saved.updated,project,path,source);
  if(again.marker!=null||!again.answer.startsWith("Zapisane testy obejmują 2/2"))return new Result(HOLD);
  return new Result(saved.answer+"\nZapamiętałem Twoje oczekiwanie dla brakującej gałęzi. "+again.answer+" Kod bez zmian.",saved.updated,null);
 }
}
