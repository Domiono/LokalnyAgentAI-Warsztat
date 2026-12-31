package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class CopyTests067{
 static final String BAD="Nie skopiowałem sprawdzonych testów. Wymagam tego samego prostego wzoru (dopuszczam inne nazwy funkcji i argumentów), co najmniej trzech zróżnicowanych zaliczonych przykładów źródłowych oraz kompletnych zgodnych wyników w obu plikach. Nie zmieniam kodu ani istniejących oczekiwań.";
 static final String STALE="Plik, projekt lub zapisane testy zmieniły się podczas kopiowania. Pamięć testów bez zmian.";
 static String[] request(String text){
  if(text==null||text.length()>400)return null;String t=text.trim().replaceAll("[.!?]+$","");
  Matcher m=Pattern.compile("(?iu)skopiuj sprawdzone testy z (?:pliku )?(.+?) do (?:pliku )?(.+)").matcher(t);
  if(m.matches())return new String[]{m.group(1),m.group(2)};
  if(NaturalChat.fold(t).startsWith("skopiuj sprawdzone testy"))return new String[]{"",""};
  return null;
 }
 static void need(boolean yes)throws IOException{if(!yes)throw new IOException(BAD);}
 static ExampleMemory059.Result plan(String raw,String project,String src,String dst,String source,String destination)throws Exception{
  need(FunctionProbe059.safe(src)&&FunctionProbe059.safe(dst)&&!src.equals(dst)&&src.substring(src.lastIndexOf('.')).equalsIgnoreCase(dst.substring(dst.lastIndexOf('.'))));
  need(RepairTransfer067.same(RepairTransfer067.simple(src,source),RepairTransfer067.simple(dst,destination)));
  double[][] tests=RepairTransfer067.tests(raw,project,src);need(ExampleRepair059.diverse(tests));
  ExampleMemory059.Result sourceProof=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("patch",src,null),src,source);
  need(sourceProof.count==tests.length&&sourceProof.passed==tests.length);
  JSONArray before=ExampleMemory059.checked(raw).optJSONArray(RepairLesson065.key(project,dst));int oldCount=before==null?0:before.getJSONArray(1).length();
  ExampleMemory059.Result target=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("save",dst,tests),dst,destination);
  need(target.count>0&&target.passed==target.count&&target.count>=oldCount);
  int added=target.count-oldCount;
  return new ExampleMemory059.Result("Skopiowałem sprawdzone testy z "+src+" do "+dst+": "+added+" nowych, "+(tests.length-added)+" już identycznych. Źródło: "+tests.length+"/"+tests.length+", cel: "+target.passed+"/"+target.count+" zaliczonych. To odziedziczone przykłady, nie nowe niezależne próby. Sprawdziłem wzory lokalnie bez uruchamiania projektu; kod bez zmian.",target.updated);
 }
}
