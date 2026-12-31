package pl.localagent.ai;
import java.util.*;
import org.json.JSONObject;

/** Evaluate saved independent examples against candidate overlay, without applying. */
final class ProjectPatchTests065 {
 static final String BAD="Nie mam jednej aktualnej poprawki lub jednej grupy poprawek w tym projekcie.";
 static final String STALE="Projekt, pliki, poprawka albo zapisane testy zmieniły się podczas kontroli. Powtórz sprawdzenie.";
 static final String PARTIAL="Nie mam pełnego spisu plików. Nie potwierdzam projektu.";
 static boolean request(String t){
  return Arrays.asList("przetestuj cala poprawke przed zapisem","sprawdz cala poprawke przed zapisem","powtorz wszystkie testy przed zapisem","przetestuj cala grupe poprawek","sprawdz regresje calej poprawki").contains(NaturalChat.fold(t).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$",""));
 }
 static class Row{
  final int lost;final String path,text;
  Row(int l,String p,String t){lost=l;path=p;text=t;}
 }
 static String report(String raw,String project,Map<String,String> sources,Map<String,String> overlay)throws Exception{
  JSONObject data=ExampleMemory059.checked(raw);int before=0,after=0,total=0,gain=0,lost=0;
  List<String> unverified=new ArrayList<>();Set<String> checkedPaths=new HashSet<>();List<Row> lines=new ArrayList<>();
  for(Map.Entry<String,String> entry:new TreeMap<>(sources).entrySet()){
   String p=entry.getKey();if(!FunctionProbe059.safe(p)||!data.has(ExampleMemory059.digest(project+"\n"+p)))continue;
   checkedPaths.add(p);ExampleMemory059.Result a=null,b=null;
   try{ExampleMemory059.Request req=new ExampleMemory059.Request("patch",p,null);a=ExampleMemory059.apply(raw,project,req,p,entry.getValue());b=overlay.containsKey(p)?ExampleMemory059.apply(raw,project,req,p,overlay.get(p)):a;}catch(Exception ignored){}
   if(a==null||b==null||a.count<1||a.count!=b.count){unverified.add(p);continue;}
   int n=a.count,g=Integer.bitCount(b.mask&~a.mask),l=Integer.bitCount(a.mask&~b.mask);
   before+=a.passed;after+=b.passed;total+=n;gain+=g;lost+=l;
   if(overlay.containsKey(p)||l>0)lines.add(new Row(l,p,p+": przed "+a.passed+"/"+n+", po "+b.passed+"/"+n+"; naprawione "+g+"; regresje "+l+"."));
  }
  List<String> untested=new ArrayList<>();for(String p:new TreeSet<>(overlay.keySet()))if(!checkedPaths.contains(p))untested.add(p);
  Collections.sort(lines,(a,b)->a.lost!=b.lost?b.lost-a.lost:a.path.compareTo(b.path));
  StringBuilder out=new StringBuilder("Testy całej poprawki: pliki zmieniane "+overlay.size()+"; przed "+before+"/"+total+", po "+after+"/"+total+"; naprawione "+gain+"; regresje "+lost+"; niepotwierdzone pliki "+unverified.size()+"; zmieniane bez zapisanych testów "+untested.size()+".");
  for(int i=0;i<Math.min(10,lines.size());i++)out.append("\n").append(lines.get(i).text);
  if(!unverified.isEmpty())out.append("\nNieporównywalne testy: ").append(String.join(", ",unverified.subList(0,Math.min(8,unverified.size())))).append(".");
  if(!untested.isEmpty()){
   List<String> labels=new ArrayList<>();for(String p:untested.subList(0,Math.min(8,untested.size())))labels.add(p.replaceAll("[\\p{Cntrl}]","?").substring(0,Math.min(160,p.replaceAll("[\\p{Cntrl}]","?").length())));
   out.append("\nBrak zapisanych przypadków: ").append(String.join(", ",labels)).append(".");
  }
  if(lost>0||!unverified.isEmpty()||!untested.isEmpty()||total==0||after<total)out.append("\nNie zalecam zapisu wyłącznie na podstawie tych wyników.");
  return out.append("\nSprawdziłem zapisane niezależne wzory liczbowe w obecnej wersji i z propozycją w pamięci, nie uruchamiałem projektu. Nie zapisałem zmian ani historii testów.").toString();
 }
}
