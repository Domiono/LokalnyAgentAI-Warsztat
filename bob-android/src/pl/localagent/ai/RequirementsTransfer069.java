package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Inherit explicit source tests from a verified repair to an exact buggy sibling. */
final class RequirementsTransfer069{
 static final String BAD="Nie przeniosłem wymagań. Potrzebuję potwierdzonej naprawy źródłowej, dokładnie takiego samego wcześniejszego wzoru w drugim pliku i zgodnych zapisanych oczekiwań. Kod i testy bez zmian.",
 STALE="Plik, projekt, doświadczenie lub zapisane testy zmieniły się podczas kontroli. Pamięć bez zmian.";
 static String[] request(String text){
  if(text==null||text.length()>400)return null;Matcher m=Pattern.compile("(?iu)zastosuj sprawdzone wymagania z (?:pliku )?(.+?) do (?:pliku )?(.+)").matcher(text.trim().replaceFirst("[.!?]+$",""));
  return m.matches()?new String[]{m.group(1),m.group(2)}:null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static String original(String src,String source,JSONArray record)throws Exception{
  FunctionProbe059.Function f=new FunctionProbe059.Function(source,src.toLowerCase(Locale.ROOT).endsWith(".gd"));List<String> variants=new ArrayList<>();
  if(f.branchOp!=null)variants=BranchGuard066.candidates(source);
  else{
   RepairTransfer067.Parts fixed=RepairTransfer067.simple(src,source);
   for(int i=1;i<fixed.tokens.size();i+=2){String op=fixed.tokens.get(i);if(!"+-*".contains(op))continue;
    for(String sign:Arrays.asList("+","-","*"))if(!sign.equals(op))variants.add(RepairTransfer067.change(fixed,i,sign));}
  }
  String old=null;for(String v:variants)if(ExampleMemory059.digest(v).equals(record.getString(0))){need(old==null);old=v;}
  need(old!=null);return old;
 }
 static ExampleMemory059.Result plan(String proof,String raw,String project,String src,String dst,String source,String destination)throws Exception{
  need(FunctionProbe059.safe(src)&&FunctionProbe059.safe(dst)&&!src.equals(dst)&&src.substring(src.lastIndexOf('.')).equalsIgnoreCase(dst.substring(dst.lastIndexOf('.'))));
  JSONArray rec=RepairLesson065.load(proof).optJSONArray(RepairLesson065.key(project,src)),h=RepairLesson065.proof(raw,project,src);int count=h.getInt(1);
  need(rec!=null&&rec.getString(1).equals(ExampleMemory059.digest(source))&&rec.getString(2).equals(h.getString(0))&&rec.getInt(3)==count);
  String old=original(src,source,rec);need(source.equals(ExampleRepair059.plan(raw,project,src,old).proposal));
  FunctionProbe059.Function f=new FunctionProbe059.Function(source,src.toLowerCase(Locale.ROOT).endsWith(".gd"));
  if(f.branchOp!=null)need(RepairTransfer067.sameBranch(RepairTransfer067.branch(src,old),RepairTransfer067.branch(dst,destination)));
  else need(RepairTransfer067.same(RepairTransfer067.simple(src,old),RepairTransfer067.simple(dst,destination)));
  double[][] tests=RepairTransfer067.tests(raw,project,src);need(tests.length==count&&ExampleRepair059.diverse(tests));
  ExampleMemory059.Result sourceProof=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("patch",src,null),src,source);
  need(sourceProof.count==count&&sourceProof.passed==count);
  int passed=FunctionProbe059.check(dst,destination,tests).ok;need(passed<count);
  JSONObject data=ExampleMemory059.checked(raw);String srcKey=RepairLesson065.key(project,src),dstKey=RepairLesson065.key(project,dst);
  JSONArray sourceRows=data.getJSONArray(srcKey).getJSONArray(1),prior=data.optJSONArray(dstKey);int oldCount=prior==null?0:prior.getJSONArray(1).length();
  ExampleMemory059.Result target=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("save",dst,tests),dst,destination);
  need(target.count>=oldCount&&target.count>0);
  JSONArray live=ExampleMemory059.checked(target.updated==null?raw:target.updated).getJSONArray(dstKey).getJSONArray(1);
  Set<String> rows=new HashSet<>();for(int i=0;i<live.length();i++)rows.add(live.getJSONArray(i).toString());
  for(int i=0;i<sourceRows.length();i++)need(rows.contains(sourceRows.getJSONArray(i).toString()));
  if(prior!=null)for(int i=0;i<oldCount;i++)need(prior.getJSONArray(1).getJSONArray(i).toString().equals(live.getJSONArray(i).toString()));
  int added=target.count-oldCount;
  return new ExampleMemory059.Result("Przeniosłem sprawdzone wymagania z "+src+" do "+dst+": "+added+" nowych zapisanych prób. Źródło: "+count+"/"+count+", drugi plik na odziedziczonych przykładach: "+passed+"/"+count+" zaliczonych. Potwierdziłem ten sam wcześniejszy wadliwy wzór. Łącznie zapisane testy celu: "+target.passed+"/"+target.count+". To przykłady odziedziczone, nie niezależne. Nie zmieniłem kodu i nie przygotowałem poprawki.",target.updated);
 }
}
