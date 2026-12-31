package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** User-supplied new regression contradicts one previously passing numeric proposal. */
final class Counterexample069{
 static final String HOLD="Nie odrzuciłem poprawki ani nie zapisałem próby: wymagany jest jeden aktualny, sprawdzony szkic wzoru i nowy przykład, którego szkic rzeczywiście nie zalicza.",MATCH="Ta poprawka zalicza podany przykład. Nie odrzuciłem jej ani nie zmieniłem zapisanych testów.";
 static double[] request(String text){
  if(text==null||text.length()>300)return null;
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").trim().replaceFirst("[ .!?]+$","");
  Matcher m=Pattern.compile("odrzuc (?:te |ta )?poprawke:\\s*dla "+FunctionProbe059.NUMBER+"(?: i "+FunctionProbe059.NUMBER+")? wynik (?:powinien byc|ma byc) "+FunctionProbe059.NUMBER+",? zapamietaj").matcher(t);
  if(!m.matches())return null;
  return m.group(2)==null?new double[]{num(m.group(1)),num(m.group(3))}:new double[]{num(m.group(1)),num(m.group(2)),num(m.group(3))};
 }
 static double num(String s){return Double.parseDouble(s.replace(',','.'));}
 static final class Result{String answer,updated;Result(String a,String u){answer=a;updated=u;}Result(String a){this(a,null);}}
 static Result prove(String raw,String project,String path,String old,String next,double[] row)throws Exception{
  if(!FunctionProbe059.safe(path)||!ProjectReadPolicy.scrub(old).equals(old)||!ProjectReadPolicy.scrub(next).equals(next))return new Result(HOLD);
  if(!next.equals(ExampleRepair059.plan(raw,project,path,old).proposal))return new Result(HOLD);
  ExampleMemory059.Result before=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("patch",path,null),path,old),after=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("patch",path,null),path,next);
  int count=after.count;if(count<3||count>=12||before.count!=count||after.passed!=count)return new Result(HOLD);
  JSONArray saved=ExampleMemory059.checked(raw).getJSONArray(ExampleMemory059.digest(project+"\n"+path)).getJSONArray(1);
  if(row.length!=saved.getJSONArray(0).length())return new Result(HOLD);
  for(int i=0;i<saved.length();i++){
   double[] r=ExampleMemory059.numbers(saved.getJSONArray(i));boolean same=true;for(int j=0;j<row.length-1;j++)if(row[j]!=r[j])same=false;
   if(same)return new Result(HOLD);
  }
  FunctionProbe059.Function f=new FunctionProbe059.Function(next,path.toLowerCase(Locale.ROOT).endsWith(".gd"));String observed;
  try{double got=f.call(row);if(Math.abs(got-row[row.length-1])<=1e-8)return new Result(MATCH);observed=FunctionProbe059.fmt(got);}catch(FunctionProbe059.ZeroDivisor failed){observed="dzielenie przez zero";}
  ExampleMemory059.Result updated=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("save",path,new double[][]{row}),path,old);
  if(updated.updated==null||updated.count!=count+1)return new Result(HOLD);
  ExampleMemory059.Result proof=ExampleMemory059.apply(updated.updated,project,new ExampleMemory059.Request("patch",path,null),path,next);
  if(proof.count!=count+1||proof.mask!=(1<<count)-1)return new Result(HOLD);
  return new Result("Odrzuciłem szkic po nowej próbie: wynik poprawki "+observed+", oczekiwano "+ExampleMemory059.literal(row[row.length-1])+". Zapisane testy poprawki: wcześniej "+count+"/"+count+", teraz "+count+"/"+(count+1)+".\n"+updated.answer+"\nZapamiętałem Twoje oczekiwanie. Poprzedni kod pozostał bez zmian. Możesz ponownie poprosić o naprawę według zapisanych testów.",updated.updated);
 }
}
