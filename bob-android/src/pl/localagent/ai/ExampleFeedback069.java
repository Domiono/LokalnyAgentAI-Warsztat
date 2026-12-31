package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** User explicitly corrects one actual failed saved numeric expectation. */
final class ExampleFeedback069{
 static final String KEY="example_feedback069",HOLD="Nie zapamiętałem korekty: brakuje aktualnej, jednoznacznej próby z poprzednich zapisanych testów. Powtórz testy w pliku.",DIFFERENT="Podany wynik nie jest obecnie potwierdzony przez lokalny wzór. Nie zmieniłem oczekiwań ani kodu. Jeśli to ma być nowy wymagany wynik, użyj jawnej zmiany testu z argumentami.";
 static class Request{Integer index;double value;Request(Integer i,double v){index=i;value=v;}}
 static Request request(String text){
  if(text==null||text.length()>160)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").trim().replaceFirst("[ .!?]+$","");
  Matcher m=Pattern.compile("w probie ([1-9]|1[0-2]) oczekiwany wynik to "+FunctionProbe059.NUMBER+"[,]? zapamietaj").matcher(t);
  if(m.matches())return new Request(Integer.valueOf(m.group(1)),Double.parseDouble(m.group(2).replace(',','.')));
  m=Pattern.compile("nie[,]? oczekiwany wynik tej proby to "+FunctionProbe059.NUMBER).matcher(t);
  return m.matches()?new Request(null,Double.parseDouble(m.group(1).replace(',','.'))):null;
 }
 static JSONObject marker(String raw,String project,String path,String source,String answer)throws Exception{
  if(!FunctionProbe059.safe(path))return null;
  ExampleMemory059.Result a=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("patch",path,null),path,source);
  if(a.count<1||a.count>12||a.passed>=a.count)return null;
  if(answer!=null&&!answer.startsWith("Plik "+path+". Zaliczone "+a.passed+"/"+a.count+".")&&!answer.startsWith("Zapamiętałem testy dla "+path+". Zaliczone "+a.passed+"/"+a.count+"."))return null;
  return new JSONObject().put("path",path).put("source",ExampleMemory059.digest(source)).put("tests",ExampleMemory059.digest(raw)).put("count",a.count).put("failed",((1<<a.count)-1)^a.mask);
 }
 static class Result{String answer,updated;JSONObject marker;Result(String a,String u,JSONObject m){answer=a;updated=u;marker=m;}Result(String a){this(a,null,null);}}
 static Result proposal(String raw,String project,String path,String source,JSONObject prior,Request req)throws Exception{
  JSONObject current=marker(raw,project,path,source,null);
  if(current==null||prior==null||!GoalContract068.canonical(current).equals(GoalContract068.canonical(prior)))return new Result(HOLD);
  int failed=current.getInt("failed"),count=current.getInt("count"),index;
  if(req.index==null){if(Integer.bitCount(failed)!=1)return new Result(HOLD);index=Integer.numberOfTrailingZeros(failed)+1;}else index=req.index;
  if(index<1||index>count||(failed&(1<<(index-1)))==0)return new Result(HOLD);
  JSONArray rows=ExampleMemory059.checked(raw).getJSONArray(ExampleMemory059.digest(project+"\n"+path)).getJSONArray(1);
  double[] old=ExampleMemory059.numbers(rows.getJSONArray(index-1));FunctionProbe059.Function f=new FunctionProbe059.Function(source,path.toLowerCase(Locale.ROOT).endsWith(".gd"));double actual;
  try{actual=f.call(old);}catch(FunctionProbe059.ZeroDivisor ex){return new Result(DIFFERENT);}
  if(Math.abs(actual-req.value)>1e-8)return new Result(DIFFERENT);
  double[] fresh=old.clone();fresh[fresh.length-1]=req.value;
  ExampleMemory059.Result corrected=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("change",path,new double[][]{old,fresh}),path,source);
  if(corrected.updated==null)return new Result(HOLD);
  ExampleMemory059.Result proof=ExampleMemory059.apply(corrected.updated,project,new ExampleMemory059.Request("patch",path,null),path,source);
  int oldmask=((1<<count)-1)^failed;
  if(proof.count!=count||proof.mask!=(oldmask|(1<<(index-1))))return new Result(HOLD);
  return new Result(corrected.answer+"\nZapamiętałem Twoją korektę oczekiwania po ponownym potwierdzeniu wyniku. Kod bez zmian.",corrected.updated,marker(corrected.updated,project,path,source,null));
 }
}
