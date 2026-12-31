package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;

final class NegativeLesson065 {
 static final String KEY="negative_lessons065",
 BAD="Nie zapisałem odrzucenia. Potrzebuję jednej oczekującej poprawki wzoru i potwierdzonych niezaliczonych testów CSV. Kod i propozycja bez zmian.",
 BLOCK="Pamiętam, że dokładnie ta poprawka została odrzucona po niezaliczonych testach CSV. Ponownie potwierdziłem tę samą porażkę. Nie powtarzam propozycji.",
 UNAVAILABLE="Ta poprawka była już odrzucona po niezaliczonych testach CSV, ale teraz nie mogę odczytać tego samego pliku dowodowego. Nie powtarzam propozycji. Udostępnij testy albo jawnie usuń pamięć odrzuconych poprawek dla tego pliku.",
 DROP="Usunąłem pamięć odrzuconych poprawek dla wybranego pliku. Kod bez zmian.";
 static final class Unavailable extends IOException{Unavailable(){super(UNAVAILABLE);}}
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static boolean safeCsv(String p){return p!=null&&p.matches("(?i)[A-Za-z0-9_./-]{1,140}\\.csv")&&ProjectRoutines065.safePath(p);}
 static String[] request(String s){
  if(s==null||s.length()>350)return null;String t=s.trim().replaceAll("[ .!?]+$","");
  Matcher m=Pattern.compile("(?iu)(?:odrzuć|odrzuc) poprawk[ęe] po testach z (?:pliku )?(.{1,160})").matcher(t);
  if(m.matches())return safeCsv(m.group(1))?new String[]{"reject",m.group(1)}:new String[]{"bad",null};
  m=Pattern.compile("(?iu)(?:usuń|usun) (?:pamięć|pamiec) odrzuconych poprawek w (?:pliku )?(.{1,185})").matcher(t);
  if(m.matches())return FunctionProbe059.safe(m.group(1))?new String[]{"drop",m.group(1)}:new String[]{"bad",null};
  return null;
 }
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=40000);JSONObject d=new JSONObject(raw);need(raw.equals(d.toString())&&d.length()<=24);
  for(Iterator<String> it=d.keys();it.hasNext();){String k=it.next();JSONArray v=d.getJSONArray(k);need(ExampleMemory059.SHA.matcher(k).matches()&&v.length()==5);
   for(int i:new int[]{0,1,2,4})need(v.get(i) instanceof String&&ExampleMemory059.SHA.matcher(v.getString(i)).matches());
   need(v.get(3) instanceof String&&safeCsv(v.getString(3)));
  }return d;
 }
 static String sha(String s)throws Exception{return ExampleMemory059.digest(s);}
 static String key(String project,String path)throws Exception{return RepairLesson065.key(project,path);}
 /** Lookup may be requested by reviewed Java/JS repairs as well as Python/GDScript.
  * The negative lesson writer remains limited to proven Python/GDScript cases.
  * This is a read-only key lookup, not permission to learn or write other files. */
 static String lookupKey(String project,String path)throws Exception{
  if(FunctionProbe059.safe(path))return key(project,path);
  need(project!=null&&ExampleMemory059.SHA.matcher(project).matches()&&ProjectRoutines065.safePath(path)
    &&(path.endsWith(".java")||path.endsWith(".js")));
  return sha(project+"\n"+path);
 }
 static String proof(String tests,String project,String path)throws Exception{return RepairLesson065.proof(tests,project,path).getString(0);}
 static boolean failed(String out){
  Matcher m=Pattern.compile("^Testy poprawki .+?: przed (\\d+)/(\\d+), po (\\d+)/(\\d+); poprawione \\d+; regresje (\\d+); niepotwierdzone (\\d+)\\.").matcher(out);
  return m.find()&&m.group(2).equals(m.group(4))&&Integer.parseInt(m.group(4))>Integer.parseInt(m.group(3))&&m.group(6).equals("0");
 }
 static final class Result { final String updated,answer;Result(String u,String a){updated=u;answer=a;} }
 static Result reject(String raw,String project,String path,String old,String next,String tests,String csvPath,String csv)throws Exception{
  need(safeCsv(csvPath));JSONObject d=load(raw);String k=key(project,path);
  String report=CsvPatchCompare063.compare(path,old,next,csv);
  if(!failed(report))return new Result(null,BAD+"\n"+report);
  if(!d.has(k)&&d.length()>=24)return new Result(null,"Pamięć odrzuconych poprawek jest pełna (24). "+BAD);
  d.put(k,new JSONArray().put(sha(old)).put(sha(next)).put(proof(tests,project,path)).put(csvPath).put(sha(csv)));
  String updated=d.toString();load(updated);
  return new Result(updated,"Odrzuciłem poprawkę i zapamiętałem potwierdzoną porażkę. Kod bez zmian.\n"+report+"\nPamiętam tylko odciski i lokalną ścieżkę zestawu testów, nie wartości ani kod.");
 }
 static Result drop(String raw,String project,String path)throws Exception{
  JSONObject d=load(raw);d.remove(key(project,path));return new Result(d.toString(),DROP);
 }
 interface Reader{String read(String path)throws Exception;}
 static boolean blocked(String raw,String project,String path,String old,String next,String tests,Reader reader)throws Exception{
  JSONArray r=load(raw).optJSONArray(lookupKey(project,path));if(r==null)return false;
  // No valid learning writer can create a Java/JS negative CSV row. If
  // storage nevertheless contains one, fail closed rather than bypass it.
  need(FunctionProbe059.safe(path));
  if(!r.getString(0).equals(sha(old))||!r.getString(1).equals(sha(next))||!r.getString(2).equals(proof(tests,project,path)))return false;
  String csvPath=r.getString(3),csv;try{csv=reader.read(csvPath);}catch(Exception e){throw new Unavailable();}
  if(!sha(csv).equals(r.getString(4)))return false;
  boolean known=failed(CsvPatchCompare063.compare(path,old,next,csv));
  try{if(!csv.equals(reader.read(csvPath)))throw new Unavailable();}catch(Exception e){throw new Unavailable();}
  return known;
 }
}
