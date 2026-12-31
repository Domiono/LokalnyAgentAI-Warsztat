package pl.localagent.ai;
import java.io.*;import java.util.*;import java.util.regex.*;
/** Actual literal JS test rows evaluated by existing bounded numeric interpreter. */
final class JsNumericGoal069{
 static final String HOLD="Nie potwierdziłem jednej bezpiecznej poprawki obliczeń JavaScript na podstawie lokalnych prób. Niczego nie zmieniłem.",STALE="Kod, próby lub zakres projektu JavaScript zmieniły się podczas kontroli. Ponów diagnozę.";
 static final String ID="[A-Za-z_][A-Za-z0-9_]{0,47}",NUM="-?(?:0|[1-9][0-9]{0,7})(?:\\.[0-9]{1,6})?";
 static final Pattern FN=Pattern.compile("export[ \\t\\r\\n]+function[ \\t]+("+ID+")[ \\t]*\\(([A-Za-z0-9_, \\t]{1,100})\\)[ \\t\\r\\n]*\\{[ \\t\\r\\n]*return[ \\t]+([A-Za-z0-9_+*/(). \\t-]{1,220}?)[ \\t]*;[ \\t\\r\\n]*\\}"),ASSERT_IMPORT=Pattern.compile("import[ \\t]+assert[ \\t]+from[ \\t]+(['\"])node:assert/strict\\1[ \\t]*;"),IMPORT=Pattern.compile("import[ \\t]*\\{([A-Za-z0-9_, \\t]{1,200})\\}[ \\t]*from[ \\t]*(['\"])([./A-Za-z0-9_-]+\\.js)\\2[ \\t]*;"),ASSERT=Pattern.compile("assert\\.(?:strictEqual|equal)\\([ \\t]*("+ID+")[ \\t]*\\([ \\t]*("+NUM+")(?:[ \\t]*,[ \\t]*("+NUM+"))?[ \\t]*\\)[ \\t]*,[ \\t]*("+NUM+")[ \\t]*\\)[ \\t]*;");
 static boolean has(String s,String p){return Pattern.compile(p).matcher(s).find();}
 static boolean request(String text){if(text==null||text.length()>300||CodingGoalHost068.authority(text,"diagnosis")==null)return false;String t=NaturalChat.fold(text);return has(t,"\\b(?:javascript|js|stron\\w*|aplikacj\\w*|web)\\b")&&has(t,"\\b(?:licz\\w*|oblicz\\w*|kwot\\w*|wynik\\w*|sum\\w*|sredni\\w*|cen\\w*|koszt\\w*|wzor\\w*)\\b")&&has(t,"\\b(?:zle|blad\\w*|nieprawidlow\\w*|niepoprawn\\w*|nie zgadza\\w*|nie dziala|bledn\\w*)\\b")&&!has(t,"\\b(?:a potem|nastepnie|rownoczesnie|oraz)\\b");}
 static boolean testPath(String p){String n=p.substring(p.lastIndexOf('/')+1);return n.endsWith(".test.js")||n.endsWith(".spec.js")||n.startsWith("test_")&&n.endsWith(".js");}
 static IOException bad(){return new IOException(HOLD);}
 static boolean nameOk(String n){return n.matches(ID)&&!FunctionProbe059.RESERVED.contains(n)&&!Arrays.asList("let","function","export","default","new","delete","typeof","void","switch","case","throw","this","NaN","Infinity","undefined","arguments","enum").contains(n);}
 static String resolve(String path,String ref,Set<String> files){String q=EsmLinkGoal069.resolve(path,ref,files);return q!=null&&!testPath(q)?q:null;}
 static int skip(String s,int at){while(at<s.length()&&Character.isWhitespace(s.charAt(at)))at++;return at;}
 static FunctionProbe059.Expression expression(String text,List<String> params)throws Exception{
  FunctionProbe059.Expression x=new FunctionProbe059.Expression(text,false);for(String t:x.tokens)if(!params.contains(t)&&!Arrays.asList("+","-","*","/","(",")").contains(t)&&!t.matches("[0-9]{1,12}(?:\\.[0-9]{1,9})?"))throw bad();
  Map<String,FunctionProbe059.NumberValue> scope=new HashMap<>();for(String p:params)scope.put(p,new FunctionProbe059.NumberValue(2.0,false));x.evaluate(scope);return x;
 }
 static class Fn{List<String> params;String expr;int start,end;Fn(List<String> p,String e,int a,int b){params=p;expr=e;start=a;end=b;}}
 static Map<String,Fn> functions(String body)throws Exception{
  if(body.length()>80000||body.contains("-----BEGIN ")||body.indexOf(0)>=0)throw bad();String clean=AndroidIdGoal069.lexical(body);int at=skip(clean,0);Map<String,Fn> out=new TreeMap<>();
  while(at<clean.length()){Matcher m=FN.matcher(clean);m.region(at,clean.length());if(!m.lookingAt()||!nameOk(m.group(1))||out.containsKey(m.group(1)))throw bad();
   List<String> params=new ArrayList<>();Set<String> seen=new HashSet<>();for(String p:m.group(2).split(",",-1)){p=p.trim();if(!nameOk(p)||p.equals(m.group(1))||!seen.add(p))throw bad();params.add(p);}if(params.size()<1||params.size()>2)throw bad();
   String expr=body.substring(m.start(3),m.end(3));if(!expr.equals(m.group(3)))throw bad();expression(expr,params);out.put(m.group(1),new Fn(params,expr,m.start(3),m.end(3)));at=skip(clean,m.end());if(out.size()>20)throw bad();
  }if(out.isEmpty())throw bad();return out;
 }
 static class TestRow{String path,name;double[] values;TestRow(String p,String n,double[] v){path=p;name=n;values=v;}String key(){return path+"\n"+name;}}
 static List<TestRow> tests(String path,String body,Set<String> files)throws Exception{
  if(body.length()>80000||body.contains("-----BEGIN ")||body.indexOf(0)>=0)throw bad();String clean=AndroidIdGoal069.lexical(body);int at=skip(clean,0);Matcher m=ASSERT_IMPORT.matcher(body);m.region(at,body.length());if(!m.lookingAt())throw bad();at=skip(clean,m.end());Map<String,String[]> bindings=new HashMap<>();List<TestRow> out=new ArrayList<>();
  while(at<clean.length()){m=IMPORT.matcher(body);m.region(at,body.length());if(!m.lookingAt())break;String q=resolve(path,m.group(3),files);if(q==null)throw bad();
   for(String raw:m.group(1).split(",",-1)){Matcher t=Pattern.compile("("+ID+")(?:[ \\t]+as[ \\t]+("+ID+"))?").matcher(raw.trim());if(!t.matches())throw bad();String n=t.group(1),local=t.group(2)==null?n:t.group(2);if(local.equals("assert")||!nameOk(n)||!nameOk(local)||bindings.put(local,new String[]{q,n})!=null)throw bad();}
   at=skip(clean,m.end());
  }
  while(at<clean.length()){m=ASSERT.matcher(clean);m.region(at,clean.length());if(!m.lookingAt()||!bindings.containsKey(m.group(1)))throw bad();String[] q=bindings.get(m.group(1));double[] row=m.group(3)==null?new double[]{Double.parseDouble(m.group(2)),Double.parseDouble(m.group(4))}:new double[]{Double.parseDouble(m.group(2)),Double.parseDouble(m.group(3)),Double.parseDouble(m.group(4))};out.add(new TestRow(q[0],q[1],row));at=skip(clean,m.end());if(out.size()>60)throw bad();}
  if(out.isEmpty()||bindings.isEmpty())throw bad();return out;
 }
 static boolean same(double a,double b){return Double.doubleToLongBits(a)==Double.doubleToLongBits(b);}
 static int evaluate(List<String> params,String expr,List<TestRow> rows)throws Exception{
  FunctionProbe059.Expression x=expression(expr,params);int ok=0;
  for(TestRow r:rows){if(r.values.length!=params.size()+1)throw bad();Map<String,FunctionProbe059.NumberValue> scope=new HashMap<>();for(int i=0;i<params.size();i++)scope.put(params.get(i),new FunctionProbe059.NumberValue(r.values[i],false));if(same(x.evaluate(scope).v,r.values[params.size()]))ok++;}return ok;
 }
 static class Result{final String answer,path,next,marker;Result(String a,String p,String n,String m){answer=a;path=p;next=n;marker=m;}}
 static Result hold(){return new Result(HOLD,null,null,null);}
 static Result inspect(Map<String,String> sources,String project,String goal){
  try{Set<String> files=new TreeSet<>(),lower=new HashSet<>(),testFiles=new TreeSet<>();for(String p:sources.keySet())if(p.endsWith(".js")){files.add(p);lower.add(p.toLowerCase(Locale.ROOT));if(testPath(p))testFiles.add(p);}if(testFiles.isEmpty())return null;
   Set<String> expected=new HashSet<>(files);expected.add("package.json");if(files.size()<2||files.size()>30||!expected.equals(sources.keySet())||!EsmLinkGoal069.manifestOk(sources)||lower.size()!=files.size())return hold();
   Map<String,List<TestRow>> by=new TreeMap<>();int total=0;for(String p:testFiles)for(TestRow row:tests(p,sources.get(p),files)){by.computeIfAbsent(row.key(),k->new ArrayList<>()).add(row);if(++total>120)return hold();}
   Map<String,Map<String,Fn>> parsed=new TreeMap<>();List<String> fail=new ArrayList<>();int before=0;
   for(Map.Entry<String,List<TestRow>> e:by.entrySet()){List<TestRow> rows=e.getValue();TestRow r=rows.get(0);if(!parsed.containsKey(r.path))parsed.put(r.path,functions(sources.get(r.path)));Fn fn=parsed.get(r.path).get(r.name);if(fn==null||rows.size()>20)return hold();
    Map<String,Double> values=new HashMap<>();for(TestRow t:rows){String key=Arrays.toString(Arrays.copyOf(t.values,t.values.length-1));Double old=values.put(key,t.values[t.values.length-1]);if(old!=null&&!same(old,t.values[t.values.length-1]))return hold();}
    int score=evaluate(fn.params,fn.expr,rows);before+=score;if(score!=rows.size())fail.add(e.getKey());
   }
   if(fail.isEmpty())return new Result("Rozpoznane jawne próby JavaScript: "+total+"/"+total+" poprawnych. Nie uruchamiałem kodu.",null,null,null);
   if(fail.size()!=1)return hold();List<TestRow> rows=by.get(fail.get(0));TestRow target=rows.get(0);Fn fn=parsed.get(target.path).get(target.name);Set<String> distinct=new HashSet<>();double[][] cases=new double[rows.size()][];for(int i=0;i<rows.size();i++){cases[i]=rows.get(i).values.clone();double[] args=Arrays.copyOf(cases[i],cases[i].length-1);for(int j=0;j<args.length;j++)if(args[j]==0)args[j]=0;distinct.add(Arrays.toString(args));}if(distinct.size()<3||!ExampleRepair059.diverse(cases))return hold();
   Set<String> wins=new TreeSet<>();for(String candidate:ExampleRepair059.candidates(fn.expr))try{if(evaluate(fn.params,candidate,rows)==rows.size())wins.add(candidate);}catch(Exception ignored){}
   if(wins.size()!=1)return hold();String old=sources.get(target.path),next=old.substring(0,fn.start)+wins.iterator().next()+old.substring(fn.end);Map<String,Fn> changed=functions(next);Map<String,Fn> original=parsed.get(target.path);if(!changed.keySet().equals(original.keySet()))return hold();for(String n:changed.keySet())if(!n.equals(target.name)&&(!changed.get(n).params.equals(original.get(n).params)||!changed.get(n).expr.equals(original.get(n).expr)))return hold();
   for(List<TestRow> values:by.values()){TestRow r=values.get(0);Fn proof=(r.path.equals(target.path)?changed:parsed.get(r.path)).get(r.name);if(evaluate(proof.params,proof.expr,values)!=values.size())return hold();}
   StringBuilder marks=new StringBuilder(project).append('\n').append(goal).append('\n');for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet())marks.append(e.getKey()).append('=').append(GodotSignalRepair066.hash(e.getValue())).append('\n');String marker=GodotSignalRepair066.hash(marks.toString()+target.path+"\n"+GodotSignalRepair066.hash(next));
   return new Result("W "+target.path+" funkcja "+target.name+" nie zalicza jawnych prób z "+testFiles.size()+" lokalnych plików testowych. Przed poprawką "+before+"/"+total+", po jednej sprawdzonej zmianie "+total+"/"+total+" prób. Zmieniam tylko wyrażenie wyniku, pozostałe funkcje i testy bez zmian. Sprawdziłem liczby bez uruchamiania JavaScript.",target.path,next,marker);
  }catch(Exception e){return hold();}
 }
}
