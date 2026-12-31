package pl.localagent.ai;
import java.io.*;
import java.nio.*;
import java.nio.charset.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Portable declarative local lesson format, all-or-nothing verified import. */
final class PortableLessons066{
 static final String FORMAT="bob-verified-read-lessons-1";
 static final int CAP=16384;
 static final String BAD="Nie przeniosłem odczytów projektu. Wymagam kompletnego pakietu zweryfikowanych lokalnych odczytów CSV/JSON/GLB/SHA-256 (bez oczekiwanych sum), bez konfliktów, danych dostępowych i niepełnych wyników. Pamięć bez zmian.",
 STALE="Projekt, plik pakietu lub zapamiętane odczyty zmieniły się podczas sprawdzania. Nie potwierdziłem operacji.",
 EXISTS="Nie nadpisałem istniejącego pliku pakietu. Wskaż nową nazwę JSON.";
 static String[] request(String text){
  if(text==null||text.length()>350)return null;String t=text.trim();
  Matcher m=Pattern.compile("(?iu)wyeksportuj odczyty projektu do pliku\\s+(.+)").matcher(t);
  if(m.matches())return new String[]{"export",m.group(1).trim()};
  m=Pattern.compile("(?iu)zaimportuj odczyty projektu z pliku\\s+(.+)").matcher(t);
  if(m.matches())return new String[]{"import",m.group(1).trim()};
  String f=NaturalChat.fold(t);if(f.startsWith("wyeksportuj odczyty projektu")||f.startsWith("zaimportuj odczyty projektu"))return new String[]{"bad",null};
  return null;
 }
 static boolean validName(String name){return name!=null&&name.matches("(?i)[A-Za-z0-9_-][A-Za-z0-9_.-]{0,100}\\.json")&&ProjectRoutines065.safePath(name)&&!PersonalMemory.sensitive(name)&&ProjectReadPolicy.scrub(name).equals(name);}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static IntentCorrections066.Target checked(String phrase,String command)throws Exception{
  need(phrase!=null&&command!=null&&IntentCorrections066.phraseOk(phrase)&&phrase.equals(IntentCorrections066.clean(phrase))&&!phrase.contains("@")&&!command.contains("@"));
  IntentCorrections066.Target t=IntentCorrections066.target(command);ReadonlyBatch065.Step step=t.plan.steps.get(0);
  need(!step.kind.equals("hash")||step.args[1]==null);return t;
 }
 static void verify(IntentCorrections066.Target t,ReadonlyBatch065.Reader reader,IntentCorrections066.Exists exists)throws Exception{
  need(exists.check(t.path));List<RoutineBaseline065.Observation> observed=RoutineBaseline065.observe(t.plan,reader);need(observed.size()==1&&observed.get(0).sha!=null);
 }
 static JSONArray decode(byte[] data)throws Exception{
  need(data!=null&&data.length>=1&&data.length<=CAP);
  String text=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(data)).toString();
  if(text.startsWith("\ufeff"))text=text.substring(1);
  JsonFormat052.validate(text);JSONObject obj=new JSONObject(text);
  need(obj.length()==2&&obj.has("format")&&obj.has("lessons")&&obj.get("format") instanceof String&&obj.getString("format").equals(FORMAT));
  JSONArray rows=obj.getJSONArray("lessons");need(rows.length()>=1&&rows.length()<=12);Set<String> keys=new HashSet<>();
  for(int i=0;i<rows.length();i++){JSONArray row=rows.getJSONArray(i);need(row.length()==2&&row.get(0) instanceof String&&row.get(1) instanceof String);
   String phrase=row.getString(0);checked(phrase,row.getString(1));need(keys.add(IntentCorrections066.key(phrase)));
  }return rows;
 }
 static byte[] exportData(String raw,String project,ReadonlyBatch065.Reader reader,IntentCorrections066.Exists exists)throws Exception{
  need(ExampleMemory059.SHA.matcher(project).matches());JSONObject rows=IntentCorrections066.load(raw).optJSONObject(project);
  need(rows!=null&&rows.length()>=1);List<String> keys=new ArrayList<>();rows.keys().forEachRemaining(keys::add);Collections.sort(keys);
  JSONArray portable=new JSONArray();
  for(String key:keys){JSONArray row=rows.getJSONArray(key);IntentCorrections066.Target t=checked(row.getString(0),row.getString(1));need(t.fingerprint.equals(row.getString(2)));verify(t,reader,exists);portable.put(new JSONArray().put(row.getString(0)).put(row.getString(1)));}
  byte[] data=new JSONObject().put("format",FORMAT).put("lessons",portable).toString().getBytes(StandardCharsets.UTF_8);decode(data);return data;
 }
 static final class Result {final String updated;final int added,unchanged;Result(String u,int a,int s){updated=u;added=a;unchanged=s;}String answer(){return "Zaimportowałem sprawdzone odczyty do bieżącego projektu: "+added+" nowych, "+unchanged+" już identycznych. Ponownie potwierdziłem kompletne lokalne odczyty w tym folderze. Nie przenoszę wyników ani nie uruchamiam zapisanych poleceń automatycznie. Pliki bez zmian.";}}
 static Result importData(String raw,String project,byte[] data,ReadonlyBatch065.Reader reader,IntentCorrections066.Exists exists)throws Exception{
  need(ExampleMemory059.SHA.matcher(project).matches());JSONObject d=IntentCorrections066.load(raw),rows=d.optJSONObject(project);
  if(rows==null){need(d.length()<8);rows=new JSONObject();}
  JSONArray imported=decode(data);List<IntentCorrections066.Target> prepared=new ArrayList<>();int added=0;
  for(int i=0;i<imported.length();i++){JSONArray row=imported.getJSONArray(i);String phrase=row.getString(0),command=row.getString(1),key=IntentCorrections066.key(phrase);IntentCorrections066.Target t=checked(phrase,command);
   JSONArray entry=new JSONArray().put(phrase).put(command).put(t.fingerprint),previous=rows.optJSONArray(key);
   if(previous!=null)need(previous.toString().equals(entry.toString()));else{rows.put(key,entry);added++;}
   prepared.add(t);
  }
  need(rows.length()<=12);
  for(IntentCorrections066.Target t:prepared)verify(t,reader,exists);
  d.put(project,rows);String updated=d.toString();IntentCorrections066.load(updated);return new Result(updated,added,imported.length()-added);
 }
 static String exported(String name){return "Wyeksportowałem sprawdzone odczyty do lokalnego pliku "+name+". Możesz przenieść go razem z plikami projektu na drugi komputer. Pakiet zawiera wyłącznie nazwy skrótów i polecenia z względnymi ścieżkami (mogą ujawniać nazwy plików i kolumn), bez wyników, historii czy danych dostępowych. Nie wysłałem go do sieci.";}
}
