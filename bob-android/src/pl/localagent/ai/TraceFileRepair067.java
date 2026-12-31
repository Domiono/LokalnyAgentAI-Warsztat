package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.io.*;
import org.json.*;
final class TraceFileRepair067 {
 static final String LABEL="Napraw brakujący plik z wklejonego tracebacku (raport nie jest zapisywany)",BAD="Nie potwierdziłem jednej bezpiecznej poprawki brakującej ścieżki. Wymagam zgodnego odczytu lokalnego pliku i jednego podobnego pliku w tym samym katalogu. Niczego nie zmieniłem.",STALE="Plik źródłowy, plik danych lub zakres projektu zmienił się podczas kontroli ścieżki. Wklej aktualny traceback.",BUSY=TraceNameRepair066.BUSY;
 static final String PATH="[A-Za-z0-9_-][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*\\.(?:json|txt|md|toml|yaml|yml)",ID=FunctionProbe059.NAME;
 static final Pattern ERROR=Pattern.compile("FileNotFoundError: \\[Errno 2\\] No such file or directory: '("+PATH+")'");
 static final Pattern READ=Pattern.compile("^\\s*(?:(?:with\\s+)|(?:return\\s+)|(?:"+ID+"\\s*=\\s*))?open\\s*\\(\\s*(['\"])("+PATH+")\\1\\s*(?:,\\s*(['\"])(r|rt|rb)\\3\\s*)?(?:,\\s*encoding\\s*=\\s*(['\"])(utf-8|utf8)\\5\\s*)?\\)(?:\\.read\\(\\))?(?:\\s+as\\s+"+ID+"\\s*:)?\\s*(?:#.*)?$");
 static void need(boolean b)throws IOException{if(!b)throw new IOException(BAD);}
 static String request(String text){
  if(text==null||text.length()>8000)return null;
  String[] rows=text.replace("\r\n","\n").split("\n",-1);
  if(rows.length>1&&rows[1].equals(DivisionTrace059.PY)&&Arrays.asList("napraw ten blad","popraw ten blad","pomoz mi naprawic ten blad","napraw blad z raportu").contains(NaturalChat.fold(rows[0]).replaceAll("[ .!?:]+$",""))&&text.trim().substring(text.trim().lastIndexOf('\n')+1).startsWith("FileNotFoundError:"))return String.join("\n",Arrays.asList(rows).subList(1,rows.length));
  return null;
 }
 static boolean valid(String p){return p.length()<=160&&p.matches(PATH)&&!p.toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private_key).*");}
 static String inspect(String source,int line,String fragment,String missing,String target)throws Exception{
  PythonLocalImport064.check(source);String[] raw=source.split("(?<=\\n)",-1), rows=source.split("\\r?\\n",-1);
  need(line>=1&&line<=rows.length&&rows[line-1].trim().equals(fragment)&&rows[line-1].matches("[\\x00-\\x7F]*"));
  for(int i=0;i<rows.length;i++)if(i!=line-1)need(!Pattern.compile("\\bopen\\b").matcher(rows[i]).find());
  need(!Pattern.compile("\\b(?:chdir|fchdir|exec|eval|globals|locals|__import__)\\s*\\(|\\bimport\\s*\\*").matcher(source).find());
  Matcher m=READ.matcher(rows[line-1]);need(m.matches()&&m.group(2).equals(missing));
  raw[line-1]=raw[line-1].substring(0,m.start(2))+target+raw[line-1].substring(m.end(2));
  String next=String.join("",raw);PythonLocalImport064.check(next);return next;
 }
 interface Exists{boolean exists(String path)throws Exception;}
 static class Result{String answer,path,next,source,marker;Result(String a,String p,String n,String s,String m){answer=a;path=p;next=n;source=s;marker=m;}}
 static String dir(String p){return p.substring(0,p.lastIndexOf('/')+1);}
 static String ext(String p){return p.substring(p.lastIndexOf('.'));}
 static String stem(String p){return p.substring(p.lastIndexOf('/')+1,p.lastIndexOf('.'));}
 static Result scan(String trace,String stored,List<String> files,String project,ProjectAudit052.Reader reader,Exists exists)throws Exception{
  String path,missing,fragment;int line;String inventory=ExampleMemory059.digest(String.join("\n",files));JSONObject stamp;byte[] b;
  if(stored!=null){
   stamp=new JSONObject(stored);if(!project.equals(stamp.getString("project"))||!inventory.equals(stamp.getString("inventory")))throw new IOException(STALE);
   path=stamp.getString("path");missing=stamp.getString("missing");line=stamp.getInt("line");if(!files.contains(path))throw new IOException(STALE);
   b=ProjectAudit052.read(reader,path);if(!ProjectAudit052.hash(b).equals(stamp.getString("source")))throw new IOException(STALE);
   String[] rows=TraceAudit052.text(b).split("\\r?\\n",-1);if(line<1||line>rows.length)throw new IOException(STALE);fragment=rows[line-1].trim();
  }else{
   PastedTrace065.inspect(trace,files,reader);String[] rows=trace.split("\\n");
   Matcher err=ERROR.matcher(rows[rows.length-1]);need(err.matches());missing=err.group(1);
   int pos=-1;for(int i=1;i<rows.length-1;i++)if(TraceReference059.FRAME.matcher(rows[i]).matches())pos=i;
   need(pos>0&&pos+1<rows.length-1);fragment=rows[pos+1].trim();
   List<TraceAudit052.Location> hits=TraceAudit052.locations(rows[pos],files);need(hits.size()==1&&FunctionProbe059.safe(hits.get(0).path));path=hits.get(0).path;line=hits.get(0).line;b=ProjectAudit052.read(reader,path);
   stamp=new JSONObject().put("project",project).put("inventory",inventory).put("path",path).put("line",line).put("missing",missing).put("source",ProjectAudit052.hash(b));
  }
  need(!path.contains("/")&&valid(missing)&&!exists.exists(missing));
  List<String> options=new ArrayList<>();String old=stem(missing);
  for(String p:files)if(valid(p)&&dir(p).equals(dir(missing))&&ext(p).equals(ext(missing))&&old.length()>=4){int d=TraceNameRepair066.distance(old,stem(p));if(d>=1&&d<=2)options.add(p);}
  need(options.size()==1);String target=options.get(0);byte[] data=ProjectAudit052.read(reader,target);String sha=ProjectAudit052.hash(data);
  if(stored!=null&&(!target.equals(stamp.getString("target"))||!sha.equals(stamp.getString("target_sha"))))throw new IOException(STALE);
  stamp.put("target",target).put("target_sha",sha);
  String source=TraceAudit052.text(b),next=inspect(source,line,fragment,missing,target);
  need(Arrays.equals(b,ProjectAudit052.read(reader,path))&&Arrays.equals(data,ProjectAudit052.read(reader,target))&&!exists.exists(missing));
  return new Result("FileNotFoundError: zgodny ostatni wiersz "+ProjectAudit052.label(path)+":"+line+". Brak lokalnej ścieżki odczytu "+ProjectAudit052.label(missing)+"; jedyny podobny istniejący plik w tym samym katalogu i formacie to "+ProjectAudit052.label(target)+". Przygotowałem zmianę jednego literału ścieżki odczytu. Nie pobierałem plików ani nie uruchomiłem projektu. Zatwierdź zapis.",path,next,source,stamp.toString());
 }
}
