package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
final class TypedConditionRepair067 {
 static final String BAD="Nie potwierdziłem jednej poprawki warunku na podstawie testów. Wymagam 4–100 rozpoznanych prób, co najmniej jednej poprawnej i jednej błędnej, oraz dokładnie jednej zmiany operatora przechodzącej wszystkie próby. Bez zmian.",STALE="Funkcja, dane testowe lub zakres projektu zmieniły się podczas kontroli warunku. Ponów diagnozę.",BUSY=TraceNameRepair066.BUSY;
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static String[] request(String t){Matcher m=Pattern.compile("(?iu)(?:napraw|popraw)\\s+(?:warunki|warunek)\\s+funkcji\\s+w\\s+pliku\\s+("+FunctionProbe059.PATH+")\\s+z\\s+testami\\s+(?:z\\s+pliku\\s+)?([A-Za-z0-9_./-]{1,140}\\.csv)[?!]?").matcher(t.trim());return m.matches()?new String[]{m.group(1),m.group(2)}:null;}
 static String[] substitutions(String t){switch(t){case "and":return new String[]{"or"};case "or":return new String[]{"and"};case "==":return new String[]{"!="};case "!=":return new String[]{"=="};case "<":return new String[]{"<=",">",">="};case "<=":return new String[]{"<",">",">="};case ">":return new String[]{">=","<","<="};case ">=":return new String[]{">","<","<="};default:return new String[0];}}
 static class Result{String answer,path,source,next,marker;Result(String a,String p,String s,String n,String m){answer=a;path=p;source=s;next=n;marker=m;}}
 static Result scan(String task,String source,String csv,String project,String inventory)throws Exception{
  String[] q=request(task);need(q!=null);String path=q[0];List<String> base=TypedFunctionCases067.results(path,source,csv);need(base.size()>=4&&!base.contains("unknown")&&base.contains("pass")&&base.contains("fail"));
  TypedFunctionCases067.Function f=new TypedFunctionCases067.Function(path,source);Set<List<Object>> distinct=new HashSet<>();for(List<Object> row:TypedFunctionCases067.cases(csv,f.params))distinct.add(new ArrayList<>(row.subList(0,row.size()-1)));need(distinct.size()>=4);
  Matcher r=Pattern.compile("(?m)^[ \\t]+return[ \\t]+([^\\r\\n]+)").matcher(source);need(r.find());String body=r.group(1);int start=r.start(1);need(!r.find());
  Matcher token=TypedFunctionCases067.TOK.matcher(body);int at=0,ops=0;List<String[]> found=new ArrayList<>();
  while(at<body.length()){
   if(body.substring(at).trim().isEmpty())break;
   token.region(at,body.length());need(token.lookingAt());String t=token.group().trim();int a=start+token.end()-t.length(),b=start+token.end();
   for(String op:substitutions(t)){
    need(++ops<=24);String next=source.substring(0,a)+op+source.substring(b);
    try{List<String> rows=TypedFunctionCases067.results(path,next,csv);if(rows.size()==base.size()&&!rows.contains("unknown")&&!rows.contains("fail"))found.add(new String[]{t,op,next});}catch(Exception e){continue;}
   }
   at=token.end();
  }
  need(ops>0&&found.size()==1);String[] hit=found.get(0);int ok=Collections.frequency(base,"pass");
  String marker=ExampleMemory059.digest(project+"\n"+inventory+"\n"+path+"\n"+source+"\n"+csv+"\n"+hit[2]);
  return new Result("Potwierdziłem jedną poprawkę warunku "+hit[0]+" → "+hit[1]+": wcześniej "+ok+"/"+base.size()+" prób, po zmianie "+base.size()+"/"+base.size()+". Wszystkie wcześniej zaliczone próby nadal przechodzą. Przygotowałem zmianę jednego operatora w "+path+". To ograniczona ocena wyrażenia, nie uruchomienie projektu. Zatwierdź zapis.",path,source,hit[2],marker);
 }
}
