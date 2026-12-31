package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;

final class ProjectVocabulary065{
 static final String KEY="project_vocabulary065",
 BAD="Nie potwierdziłem nazwy modułu. Wskaż dokładny istniejący plik kodu i krótką nazwę bez poufnych danych.",
 MISSING="Nie znam tej nazwy modułu w wybranym projekcie. Możesz napisać „Nazwij plik Player.gd jako sterowanie gracza”.",
 STALE="Plik przypisany do modułu jest niedostępny lub niezweryfikowany. Nie szukam zamiennika. Wskaż poprawny plik ponownie.",
 CHANGED="Plik zmienił się od nadania nazwy; pokazuję bieżącą wersję z tej samej ścieżki.";
 static final Set<String> RESERVED=new HashSet<>(Arrays.asList("ten","ten plik","znaleziony","znaleziony plik","tego pliku","projekt","projektu","pliki"));
 static boolean labelOk(String s){return ProjectRoutines065.valid(s)&&Pattern.compile("[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż]").matcher(s).find()&&!RESERVED.contains(NaturalChat.fold(s));}
 static boolean pathOk(String p){return p!=null&&p.matches("(?i)[A-Za-z0-9_./ -]{1,160}\\.(?:py|gd|json|js|ts|html|css|md|txt|java|kt|cpp|h|c|cs)")&&p.length()<=160&&p.split("/",-1).length<=8&&ProjectRoutines065.safePath(p)&&!PersonalMemory.sensitive(p)&&ProjectReadPolicy.scrub(p).equals(p);}
 static final class Command {final String mode,label,path;final int start,end;Command(String m,String l,String p,int s,int e){mode=m;label=l;path=p;start=s;end=e;}}
 static Command request(String text){
  if(text==null||text.length()>400||text.contains("\n")||text.contains("\r"))return null;
  String t=text.trim().replaceAll("[ .!?]+$","");
  Matcher m=Pattern.compile("(?iu)(nazwij|przypisz|zmień|zmien) plik (.{1,160}?) jako (.{1,40})").matcher(t);
  if(m.matches())return new Command(NaturalChat.fold(m.group(1)).equals("zmien")?"replace":"save",m.group(3),m.group(2),0,0);
  m=Pattern.compile("(?iu)(?:zapamiętaj|zapamietaj|zastąp|zastap) nazw[ęe] modu[łl]u (.{1,40}?) jako plik (.{1,160})").matcher(t);
  if(m.matches())return new Command(NaturalChat.fold(t).startsWith("zastap")?"replace":"save",m.group(1),m.group(2),0,0);
  m=Pattern.compile("(?iu)(?:usuń|usun) nazw[ęe] modu[łl]u (.{1,40})").matcher(t);
  if(m.matches())return new Command("drop",m.group(1),null,0,0);
  m=Pattern.compile("(?iu)(?:pokaż|pokaz|odczytaj) kod modu[łl]u (.{1,40})").matcher(t);
  if(m.matches())return new Command("read",m.group(1),null,1,40);
  ProjectContext059.Request r=ProjectContext059.request(t,null);
  if(r!=null&&Arrays.asList("read","range").contains(r.action)&&labelOk(r.path))return new Command(r.action,r.path,null,r.start,r.end);
  return null;
 }
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static JSONObject load(String raw)throws Exception{
  need(raw!=null&&raw.length()<=60000);JSONObject d=new JSONObject(raw);need(d.toString().equals(raw)&&d.length()<=8);
  for(Iterator<String> it=d.keys();it.hasNext();){String p=it.next();JSONObject rows=d.getJSONObject(p);need(ExampleMemory059.SHA.matcher(p).matches()&&rows.length()<=12);
   for(Iterator<String> keys=rows.keys();keys.hasNext();){String k=keys.next();JSONArray r=rows.getJSONArray(k);
    need(r.length()==3&&r.get(0) instanceof String&&r.get(1) instanceof String&&r.get(2) instanceof String&&labelOk(r.getString(0))
     &&k.equals(NaturalChat.fold(r.getString(0)))&&pathOk(r.getString(1))&&ExampleMemory059.SHA.matcher(r.getString(2)).matches());
   }
  }return d;
 }
 interface Read{byte[] read(String path)throws Exception;}
 static byte[] source(Read read,String path)throws Exception{
  need(pathOk(path));byte[] raw=read.read(path);need(raw!=null&&raw.length<=80000);
  String txt=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();
  need(!txt.trim().isEmpty()&&txt.indexOf(0)<0&&ProjectReadPolicy.scrub(txt).equals(txt));return raw;
 }
 static String sha(byte[] b)throws Exception{return ExampleMemory059.digest(StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(b)).toString());}
 static final class Result {final String answer,updated;final JSONObject anchor;Result(String a,String u,JSONObject x){answer=a;updated=u;anchor=x;}Result(String a){this(a,null,null);}}
 static Result apply(String raw,String project,Command c,Read reader)throws Exception{
  need(labelOk(c.label)&&ExampleMemory059.SHA.matcher(project).matches());JSONObject d=load(raw);
  JSONObject rows=d.optJSONObject(project);if(rows==null)rows=new JSONObject();String key=NaturalChat.fold(c.label);JSONArray old=rows.optJSONArray(key);
  if(Arrays.asList("read","range").contains(c.mode)){
   if(old==null)return new Result(MISSING);
   String label=old.getString(0),path=old.getString(1);
   try{
    byte[] content=source(reader,path);
    ProjectContext059.Result result=ProjectContext059.run(new ProjectContext059.Request(c.mode,path,c.start,c.end),null,project,p->{if(!path.equals(p))throw new IOException(STALE);return content;});
    if(!Arrays.equals(content,source(reader,path)))return new Result(STALE);
    String header="Rozpoznałem moduł "+label+": "+path+".\n";
    if(!sha(content).equals(old.getString(2)))header+=CHANGED+"\n";
    return new Result(header+result.answer,null,result.anchor);
   }catch(Exception e){return new Result(STALE);}
  }
  String answer;
  if(c.mode.equals("drop")){
   if(old==null)return new Result(MISSING);rows.remove(key);if(rows.length()==0)d.remove(project);
   answer="Usunąłem nazwę modułu. Plik bez zmian.";
  }else{
   need(Arrays.asList("save","replace").contains(c.mode)&&pathOk(c.path));
   if(old!=null&&c.mode.equals("save"))return new Result("Ta nazwa już istnieje. Użyj „Zmień plik [ścieżka] jako [nazwa]”, aby wskazać inny plik.");
   if(old==null&&c.mode.equals("replace"))return new Result(MISSING);
   if(old==null&&(rows.length()>=12||!d.has(project)&&d.length()>=8))return new Result("Pamięć nazw modułów pełna. Usuń niepotrzebną nazwę.");
   byte[] content=source(reader,c.path);if(!Arrays.equals(content,source(reader,c.path)))return new Result(STALE);
   rows.put(key,new JSONArray().put(c.label).put(c.path).put(sha(content)));d.put(project,rows);
   answer="Nauczyłem się nazwy modułu "+c.label+": "+c.path+". Możesz prosić „Pokaż plik "+c.label+"” lub o konkretne wiersze. Tylko lokalny odczyt, bez zmian kodu.";
  }
  String updated=d.toString();load(updated);return new Result(answer,updated,null);
 }
}
