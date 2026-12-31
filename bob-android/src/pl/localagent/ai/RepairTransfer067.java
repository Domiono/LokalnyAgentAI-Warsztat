package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Generalize a proven one-operator edit only under exact parameter-renamed shape and independent tests. */
final class RepairTransfer067{
 static final String BAD="Nie przeniosłem sprawdzonej naprawy. Wymagam potwierdzonej źródłowej zmiany jednego operatora, tego samego wzoru w drugim pliku (dopuszczam inne nazwy argumentów) i niezależnych zapisanych testów, które potwierdzają tylko tę zmianę.",
 STALE="Źródło doświadczenia, wzór albo testy zmieniły się. Nie proponuję przeniesienia.";
 static String[] request(String text){
  if(text==null||text.length()>400)return null;String t=text.trim().replaceAll("[.!?]+$","");
  Matcher m=Pattern.compile("(?iu)przenie[śs] sprawdzon[ąa] napraw[ęe] wzoru z (?:pliku )?(.+?) do (?:pliku )?(.+)").matcher(t);
  if(m.matches())return new String[]{m.group(1),m.group(2)};
  if(NaturalChat.fold(t).startsWith("przenies sprawdzona naprawe wzoru"))return new String[]{"",""};
  return null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static class Parts{final FunctionProbe059.Function f;final String[] lines;final int line;final String prefix,body,suffix;final List<String> tokens,normalized;final List<Integer> starts,ends;
 Parts(FunctionProbe059.Function f,String[] l,int i,String p,String b,String s,List<String> t,List<String> n,List<Integer> a,List<Integer> z){this.f=f;lines=l;line=i;prefix=p;body=b;suffix=s;tokens=t;normalized=n;starts=a;ends=z;}}
 static Parts simple(String path,String source)throws Exception{
  RepairLesson065.clean(source);FunctionProbe059.Function f=new FunctionProbe059.Function(source,path.toLowerCase(Locale.ROOT).endsWith(".gd"));
  need(f.branchOp==null&&f.localExpr.isEmpty()&&f.fallback==null);String[] lines=source.split("\\n",-1);
  int index=-1;String prefix=null,body=null,suffix=null;
  for(int i=0;i<lines.length;i++){Matcher m=ExampleRepair059.LINE.matcher(lines[i]);if(m.matches()){need(index<0);index=i;prefix=m.group(1);body=m.group(2);suffix=m.group(3);}}
  need(index>=0);List<String> ts=new ArrayList<>(),norm=new ArrayList<>();List<Integer> starts=new ArrayList<>(),ends=new ArrayList<>();
  Matcher tm=FunctionProbe059.TOKEN.matcher(body);int j=0;
  while(tm.find()){String w=tm.group();ts.add(w);starts.add(tm.start());ends.add(tm.end());
   if(j%2==1){need(w.length()==1&&"+-*/".contains(w));norm.add(w);}else{int n=f.params.indexOf(w);if(n>=0)norm.add("$"+n);else{need(Character.isDigit(w.charAt(0)));norm.add(w);}}j++;}
  need(ts.equals(f.expression.tokens)&&ts.size()>=3&&ts.size()<=17&&ts.size()%2==1);
  return new Parts(f,lines,index,prefix,body,suffix,ts,norm,starts,ends);
 }
 static String change(Parts p,int index,String sign){
  String[] copy=p.lines.clone();copy[p.line]=p.prefix+p.body.substring(0,p.starts.get(index))+sign+p.body.substring(p.ends.get(index))+p.suffix;
  return String.join("\n",copy);
 }
 static boolean same(Parts a,Parts b){return a.f.gd==b.f.gd&&a.f.types.equals(b.f.types)&&Objects.equals(a.f.ret,b.f.ret)&&a.normalized.equals(b.normalized);}
 static double[][] tests(String raw,String project,String path)throws Exception{
  JSONArray rows=ExampleMemory059.checked(raw).getJSONArray(RepairLesson065.key(project,path)).getJSONArray(1);
  double[][] values=new double[rows.length()][];for(int i=0;i<rows.length();i++)values[i]=ExampleMemory059.numbers(rows.getJSONArray(i));return values;
 }
 static String inputKey(double[] r){StringBuilder b=new StringBuilder();for(int i=0;i<r.length-1;i++)b.append(r[i]==0?"0":Double.toString(r[i])).append(';');return b.toString();}
 // FunctionProbe059.call takes the full example including expected result.
 static boolean independentFailure(FunctionProbe059.Function target,Set<String> oldInputs,double[][] newTests)throws IOException{
  for(double[] row:newTests)if(!oldInputs.contains(inputKey(row))&&Math.abs(target.call(row)-row[row.length-1])>1e-8)return true;
  return false;
 }
 static class Result{final String answer,proposal;Result(String a,String p){answer=a;proposal=p;}}
 static FunctionProbe059.Function branch(String path,String source)throws Exception{
  RepairLesson065.clean(source);FunctionProbe059.Function f=new FunctionProbe059.Function(source,path.toLowerCase(Locale.ROOT).endsWith(".gd"));need(f.branchOp!=null);return f;
 }
 static List<String> normBranch(FunctionProbe059.Function f,FunctionProbe059.Expression expr){
  List<String> out=new ArrayList<>();for(String t:expr.tokens){int index=f.params.indexOf(t);out.add(index<0?t:"$"+index);}return out;
 }
 static boolean sameBranch(FunctionProbe059.Function a,FunctionProbe059.Function b){
  return a.gd==b.gd&&a.types.equals(b.types)&&Objects.equals(a.ret,b.ret)&&a.branchOp.equals(b.branchOp)
   &&normBranch(a,a.branchLeft).equals(normBranch(b,b.branchLeft))&&normBranch(a,a.branchRight).equals(normBranch(b,b.branchRight))
   &&normBranch(a,a.branchYes).equals(normBranch(b,b.branchYes))&&normBranch(a,a.expression).equals(normBranch(b,b.expression));
 }
 static Result branchPlan(JSONArray record,String testRaw,String project,String src,String dst,String source,String destination,int count)throws Exception{
  FunctionProbe059.Function fixed=branch(src,source);String before=null;
  for(String candidate:BranchGuard066.candidates(source))if(ExampleMemory059.digest(candidate).equals(record.getString(0))){need(before==null);before=candidate;}
  need(before!=null);if(!source.equals(ExampleRepair059.plan(testRaw,project,src,before).proposal))throw new IOException(STALE);
  FunctionProbe059.Function prior=branch(src,before),target=branch(dst,destination);need(sameBranch(prior,target));
  String candidate=null;for(String c:BranchGuard066.candidates(destination))if(branch(dst,c).branchOp.equals(fixed.branchOp)){need(candidate==null);candidate=c;}
  need(candidate!=null);
  double[][] oldTests=tests(testRaw,project,src),newTests=tests(testRaw,project,dst);need(ExampleRepair059.diverse(newTests));
  Set<String> oldInputs=new HashSet<>();for(double[] r:oldTests)oldInputs.add(inputKey(r));
  boolean independent=false;for(double[] r:newTests)if(!oldInputs.contains(inputKey(r))){
   try{if(Math.abs(target.call(r)-r[r.length-1])>1e-8)independent=true;}catch(FunctionProbe059.ZeroDivisor failed){independent=true;}
  }
  need(independent);need(candidate.equals(ExampleRepair059.plan(testRaw,project,dst,destination).proposal));
  FunctionProbe059.Function corrected=branch(dst,candidate);Set<Boolean> sides=new HashSet<>();for(double[] r:newTests)sides.add(corrected.branchTaken(r));need(sides.size()==2);
  int passed=FunctionProbe059.check(dst,destination,newTests).ok,total=newTests.length;
  return new Result("Przeniosłem sprawdzoną zmianę warunku "+prior.branchOp+" → "+fixed.branchOp+" z "+src+" do podobnej funkcji w "+dst+". Źródło: "+count+"/"+count+" zaliczonych prób. Drugi plik: przed "+passed+"/"+total+", po "+total+"/"+total+"; obie gałęzie i co najmniej jedna nowa niezależna próba. Przejrzyj propozycję i zatwierdź zapis. Nie uruchomiłem kodu.",candidate);
 }
 static Result plan(String raw,String testRaw,String project,String src,String dst,String source,String destination)throws Exception{
  need(FunctionProbe059.safe(src)&&FunctionProbe059.safe(dst)&&!src.equals(dst)&&src.substring(src.lastIndexOf('.')).equalsIgnoreCase(dst.substring(dst.lastIndexOf('.'))));
  JSONArray record=RepairLesson065.load(raw).optJSONArray(RepairLesson065.key(project,src));need(record!=null);
  JSONArray proof=RepairLesson065.proof(testRaw,project,src);int count=proof.getInt(1);
  if(!record.getString(1).equals(ExampleMemory059.digest(source))||!record.getString(2).equals(proof.getString(0))||record.getInt(3)!=count)throw new IOException(STALE);
  FunctionProbe059.Function actual=new FunctionProbe059.Function(source,src.toLowerCase(Locale.ROOT).endsWith(".gd"));
  if(actual.branchOp!=null)return branchPlan(record,testRaw,project,src,dst,source,destination,count);
  Parts fixed=simple(src,source);
  String before=null,oldOp=null,newOp=null;int index=-1;
  for(int i=1;i<fixed.tokens.size();i+=2){String op=fixed.tokens.get(i);if(!"+-*".contains(op))continue;
   for(String sign:Arrays.asList("+","-","*"))if(!sign.equals(op)){
    String candidate=change(fixed,i,sign);
    if(ExampleMemory059.digest(candidate).equals(record.getString(0))){need(before==null);before=candidate;index=i;oldOp=sign;newOp=op;}
  }}
  need(before!=null);if(!source.equals(ExampleRepair059.plan(testRaw,project,src,before).proposal))throw new IOException(STALE);
  Parts prior=simple(src,before),target=simple(dst,destination);need(same(prior,target));
  String candidate=change(target,index,newOp);
  double[][] oldTests=tests(testRaw,project,src),newTests=tests(testRaw,project,dst);need(ExampleRepair059.diverse(newTests));
  Set<String> oldInputs=new HashSet<>();for(double[] r:oldTests)oldInputs.add(inputKey(r));
  need(independentFailure(target.f,oldInputs,newTests));need(candidate.equals(ExampleRepair059.plan(testRaw,project,dst,destination).proposal));int passed=FunctionProbe059.check(dst,destination,newTests).ok,total=newTests.length;
  return new Result("Przeniosłem sprawdzoną zmianę operatora "+oldOp+" → "+newOp+" z "+src+" do podobnego wzoru w "+dst+". Źródło: "+count+"/"+count+" zaliczonych prób. Drugi plik: przed "+passed+"/"+total+", po "+total+"/"+total+"; co najmniej jedna nowa niezależna próba odróżnia wariant. Przejrzyj propozycję i zatwierdź zapis. Nie uruchomiłem kodu.",candidate);
 }
}
