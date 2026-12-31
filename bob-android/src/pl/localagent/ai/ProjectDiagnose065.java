package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class ProjectDiagnose065 {
 static final String BAD="Nie mam pełnego odczytu projektu w bezpiecznym limicie. Nie potwierdzam całości diagnozy.",STALE="Projekt, pliki albo testy zmieniły się podczas diagnozy. Ponów sprawdzenie.";
 static boolean request(String text){
  String t=NaturalChat.fold(text).trim().replaceAll("\\s+"," ").replaceAll("[ .!?]+$","");
  return Arrays.asList("zdiagnozuj caly projekt","znajdz co sie zepsulo w projekcie","sprawdz co sie zepsulo w projekcie","sprawdz dlaczego projekt nie dziala").contains(t)||Pattern.compile("^(?:sprawdz|zdiagnozuj) caly projekt[,:]?\\s+").matcher(t).find()&&DiagnosisProtocol.symptom(text);
 }
 static class Row{final String path,note;final int line,kind;Row(String p,int l,int k,String n){path=p;line=l;kind=k;note=n;}}
 static String inspect(Set<String> paths,Map<String,String> sources,String raw,String project,String task)throws Exception{
  List<Row> found=new ArrayList<>();int py=0,gd=0,limited=0,tests=0,failed=0;
  JSONObject data;try{data=ExampleMemory059.checked(raw);}catch(Exception e){data=new JSONObject();limited++;}
  DiagnosisProtocol.Scan rank=DiagnosisProtocol.rank(new JSONArray(sources.keySet()),sources::get,task);
  if(rank.skipped>0)limited++;
  Map<String,Integer> scores=new HashMap<>();for(DiagnosisProtocol.Candidate c:rank.candidates)scores.put(c.path,c.score);for(DiagnosisProtocol.Candidate c:rank.tests)scores.put(c.path,c.score);
  for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){
   String p=e.getKey(),s=e.getValue();
   if(p.endsWith(".py")){
    py++;PythonLexical063.Result r=PythonLexical063.scan(s);
    if(r.status.equals("error"))found.add(new Row(p,r.line,0,"Błąd leksykalny Python: "+r.detail));else if(r.status.equals("held"))limited++;
    if(s.replace("\r\n","\n").replace("\r","\n").contains(String.valueOf((char)92)+"\n"))limited++;
    else{
     int i=0;for(String line:DiagnosisEvidence065.masked(s.replace("\r\n","\n").replace("\r","\n").split("\n",-1),".py")){
      if(++i>5000){limited++;break;}
      Matcher m=PythonImports052.IMPORT.matcher(line);if(!m.matches())m=PythonImports052.FROM.matcher(line);
      if(m.matches()&&Dependencies055.visible(m.group(1))){
       String[] res=ProjectImportAudit065.resolve(paths,p,m.group(1));
       if(res[0].equals("missing"))found.add(new Row(p,i,1,"Brak widocznego modułu "+ProjectAudit052.label(res[1])));
       else if(res[0].equals("unknown")||res[0].equals("ambiguous"))limited++;
      }else if(line.trim().startsWith("from ")||line.trim().startsWith("import "))limited++;
     }
    }
   }else{gd++;String problem=GdscriptGuard049.issue(s);if(problem==null)limited++;else found.add(new Row(p,0,0,"Ograniczona kontrola GDScript: "+problem));}
   if(FunctionProbe059.safe(p)&&data.has(ExampleMemory059.digest(project+"\n"+p))){
    ExampleMemory059.Result trial=null;try{trial=ExampleMemory059.apply(raw,project,new ExampleMemory059.Request("patch",p,null),p,s);}catch(Exception ignored){}
    if(trial==null||trial.count<1)limited++;else{tests+=trial.count;int bad=trial.count-trial.passed;failed+=bad;if(bad>0)found.add(new Row(p,0,2,"Nie przechodzi "+bad+"/"+trial.count+" zapisanych prób liczbowych"));}
   }
  }
  found.sort(Comparator.comparingInt((Row r)->-scores.getOrDefault(r.path,0)).thenComparingInt(r->r.kind).thenComparing(r->r.path).thenComparingInt(r->r.line));
  StringBuilder out=new StringBuilder("Diagnoza projektu: "+py+" plików Python, "+gd+" GDScript; zapisane próby "+(tests-failed)+"/"+tests+". Znaleziska: "+found.size()+", niepełne kontrole/niepotwierdzone odwołania: "+limited+".");
  for(int i=0;i<Math.min(8,found.size());i++){Row r=found.get(i);out.append("\n").append(ProjectAudit052.label(r.path)).append(r.line>0?":"+r.line:"").append(" — ").append(r.note).append(".");}
  if(found.size()>8)out.append("\nPokazuję pierwszych 8 znalezisk.");
  if(found.isEmpty())out.append("\nNie znalazłem potwierdzonego problemu w dostępnych kontrolach.");
  return out.append("\nAndroid: niepełna kontrola leksykalna Python, nie pełny parser. Priorytet uwzględnia związek pliku z opisanym objawem. To wskazówki, nie potwierdzenie przyczyny. Nie uruchomiłem projektu i nie zmieniłem plików.").toString();
 }
}
