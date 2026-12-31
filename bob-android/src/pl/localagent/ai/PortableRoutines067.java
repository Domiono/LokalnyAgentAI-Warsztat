package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class PortableRoutines067{
 static final String FORMAT="bob-verified-routines-1";
 static final String BAD="Nie przeniosłem rutyn. Pakiet musi zawierać 2–6 bezpiecznych lokalnych odczytów w każdej rutynie, z kompletnymi wynikami w tym projekcie, bez kolizji nazw i oczekiwanych sum. Pamięć bez zmian.";
 static String[] request(String text){
  if(text==null||text.length()>350)return null;String t=text.trim();
  Matcher m=Pattern.compile("(?iu)wyeksportuj rutyny projektu do pliku\\s+(.+)").matcher(t);if(m.matches())return new String[]{"export",m.group(1).trim()};
  m=Pattern.compile("(?iu)zaimportuj rutyny projektu z pliku\\s+(.+)").matcher(t);if(m.matches())return new String[]{"import",m.group(1).trim()};
  String f=NaturalChat.fold(t);if(f.startsWith("wyeksportuj rutyny projektu")||f.startsWith("zaimportuj rutyny projektu"))return new String[]{"bad",null};
  return null;
 }
 static void need(boolean yes)throws IOException{if(!yes)throw new IOException(BAD);}
 static ReadonlyBatch065.Plan checked(String name,List<String> rows)throws Exception{
  need(ProjectRoutines065.valid(name));ReadonlyBatch065.Plan p=ProjectRoutines065.checkPlan(rows);
  for(ReadonlyBatch065.Step step:p.steps)need(!step.kind.equals("everyday")&&(!step.kind.equals("hash")||step.args[1]==null));
  return p;
 }
 static JSONArray decode(byte[] data)throws Exception{
  need(data!=null&&data.length>=1&&data.length<=PortableLessons066.CAP);
  String text=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(data)).toString();
  if(text.startsWith("\ufeff"))text=text.substring(1);
  JsonFormat052.validate(text);JSONObject obj=new JSONObject(text);
  need(obj.length()==2&&obj.has("format")&&obj.has("routines")&&FORMAT.equals(obj.getString("format")));
  JSONArray rows=obj.getJSONArray("routines");need(rows.length()>=1&&rows.length()<=6);Set<String> names=new HashSet<>();
  for(int i=0;i<rows.length();i++){JSONArray row=rows.getJSONArray(i);need(row.length()==2&&row.get(0) instanceof String);
   String name=row.getString(0);checked(name,ProjectRoutines065.strings(row.getJSONArray(1)));need(names.add(NaturalChat.fold(name)));}
  return rows;
 }
 static void verify(ReadonlyBatch065.Plan p,ReadonlyBatch065.Reader reader)throws Exception{
  List<RoutineBaseline065.Observation> out=RoutineBaseline065.observe(p,reader);need(out.size()==p.steps.size());
  for(RoutineBaseline065.Observation x:out)need(x.sha!=null);
 }
 static byte[] exportData(String raw,String project,ReadonlyBatch065.Reader reader)throws Exception{
  need(ExampleMemory059.SHA.matcher(project).matches());JSONObject rows=ProjectRoutines065.load(raw).optJSONObject(project);
  need(rows!=null&&rows.length()>=1);List<String> keys=new ArrayList<>();rows.keys().forEachRemaining(keys::add);Collections.sort(keys);
  JSONArray portable=new JSONArray();List<ReadonlyBatch065.Plan> plans=new ArrayList<>();
  for(String key:keys){JSONArray row=rows.getJSONArray(key);plans.add(checked(row.getString(0),ProjectRoutines065.strings(row.getJSONArray(1))));portable.put(new JSONArray().put(row.getString(0)).put(row.getJSONArray(1)));}
  byte[] data=new JSONObject().put("format",FORMAT).put("routines",portable).toString().getBytes(StandardCharsets.UTF_8);decode(data);
  for(ReadonlyBatch065.Plan p:plans)verify(p,reader);
  return data;
 }
 static PortableLessons066.Result importData(String raw,String project,byte[] data,ReadonlyBatch065.Reader reader)throws Exception{
  need(ExampleMemory059.SHA.matcher(project).matches());JSONObject d=ProjectRoutines065.load(raw),rows=d.optJSONObject(project);
  if(rows==null){need(d.length()<8);rows=new JSONObject();}
  JSONArray imported=decode(data);List<ReadonlyBatch065.Plan> prepared=new ArrayList<>();int added=0;
  for(int i=0;i<imported.length();i++){
   JSONArray row=imported.getJSONArray(i);String name=row.getString(0),key=NaturalChat.fold(name);JSONArray steps=row.getJSONArray(1);
   ReadonlyBatch065.Plan p=checked(name,ProjectRoutines065.strings(steps));JSONArray entry=new JSONArray().put(name).put(steps).put(ProjectRoutines065.kinds(p)),previous=rows.optJSONArray(key);
   if(previous!=null)need(previous.toString().equals(entry.toString()));else{rows.put(key,entry);added++;}
   prepared.add(p);
  }
  need(rows.length()<=6);for(ReadonlyBatch065.Plan p:prepared)verify(p,reader);
  d.put(project,rows);String updated=d.toString();ProjectRoutines065.load(updated);return new PortableLessons066.Result(updated,added,imported.length()-added);
 }
 static String exported(String name){return "Wyeksportowałem sprawdzone rutyny do lokalnego pliku "+name+". Możesz przenieść go razem z projektem na telefon lub komputer. Pakiet zawiera nazwy rutyn i kroki z względnymi ścieżkami (mogą ujawniać nazwy plików i kolumn), bez wyników, historii, punktów odniesienia czy danych dostępowych. Nie wysłałem go do sieci.";}
 static String imported(PortableLessons066.Result r){return "Zaimportowałem sprawdzone rutyny: "+r.added+" nowych, "+r.unchanged+" już identycznych. Każdy krok potwierdziłem na lokalnych danych tego projektu; stare wyniki ani punkty odniesienia nie zostały przeniesione. Uruchom rutynę po nazwie. Pliki bez zmian.";}
}
