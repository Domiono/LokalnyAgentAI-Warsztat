package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
/** Portable script-relative reads. Bounded complete lexical shapes, no execution. */
final class CwdPathGoal069 {
 static final String HOLD="Nie potwierdziłem jednego lokalnego odczytu zależnego od katalogu uruchomienia. Niczego nie zmieniłem.", STALE="Kod, plik danych lub zakres projektu zmienił się podczas kontroli ścieżki. Ponów diagnozę.";
 static final String ID="[A-Za-z_][A-Za-z0-9_]{0,47}", PATH="[A-Za-z0-9_-][A-Za-z0-9_.-]*(?:/[A-Za-z0-9_-][A-Za-z0-9_.-]*)*\\.(?:json|txt|md|toml|yaml|yml)";
 static final String OPEN="open\\((['\"])("+PATH+")\\1,[ \\t]*(['\"])(?:r|rt)\\3,[ \\t]*encoding=(['\"])utf-8\\4\\)";
 static boolean has(String t,String r){return Pattern.compile("\\b(?:"+r+")\\b").matcher(t).find();}
 static Boolean allowed(String q){return CodingGoalHost068.authority(q.replaceAll("(?i)\\bpo uruchomieniu\\b","po starcie"),"diagnosis");}
 static boolean request(String q){
  if(q==null||q.length()>300||allowed(q)==null)return false;
  String t=NaturalChat.fold(q);
  return has(t,"python|program\\w*|skrypt\\w*|aplikacj\\w*")&&has(t,"plik\\w*|danych|konfiguracj\\w*")&&has(t,"katalog\\w*|folder\\w*|cwd")&&has(t,"inneg\\w*|innym|inny|zmian\\w*|niezalezn\\w*|dowoln\\w*|roznych")&&has(t,"nie|gubi\\w*|znik\\w*|blad\\w*|odczyt\\w*|czyt\\w*")&&!has(t,"a potem|nastepnie|rownoczesnie|oraz");
 }
 static boolean safePath(String p){return p.length()<=160&&p.matches(PATH)&&ProjectRoutines065.safePath(p)&&!Pattern.compile("secret|credential|password|token|private_key",Pattern.CASE_INSENSITIVE).matcher(p).find();}
 static boolean reserved(String x){return !MutableDefaultGoal069.nameOk(x)||Arrays.asList("Path","open","__file__").contains(x);}
 static final class Shape {String path,next;int line;Shape(String p,String n,int l){path=p;next=n;line=l;}}
 static String strip(String s){return s.replaceFirst("\\r?\\n$","");}
 static Shape shape(String body){
  if(body.length()>12000||body.contains("\0")||body.contains("-----BEGIN ")||!body.matches("(?s)[\\x00-\\x7F]*")||body.replace("\r\n","").contains("\r"))return null;
  List<String> lines=new ArrayList<>(Arrays.asList(body.split("(?<=\\n)",-1)));List<Integer> rows=new ArrayList<>();
  for(int i=0;i<lines.size();i++){String x=lines.get(i).trim();if(!x.isEmpty()&&!x.startsWith("#"))rows.add(i);}
  boolean imported=!rows.isEmpty()&&strip(lines.get(rows.get(0))).equals("from pathlib import Path");if(imported)rows.remove(0);if(rows.isEmpty())return null;
  int line=rows.get(0),at=line;Matcher m;
  if(rows.size()==1){
   String r=strip(lines.get(line));m=Pattern.compile(ID+"[ \\t]*=[ \\t]*"+OPEN+"\\.read\\(\\)").matcher(r);
   if(!m.matches()||reserved(r.substring(0,r.indexOf('=')).trim()))return null;
  }else if(rows.size()==3){
   Matcher f=Pattern.compile("def ("+ID+")\\(\\):").matcher(strip(lines.get(line)));line=rows.get(1);
   m=Pattern.compile("    with "+OPEN+" as ("+ID+"):").matcher(strip(lines.get(line)));
   if(!f.matches()||reserved(f.group(1))||!m.matches()||reserved(m.group(5))||!strip(lines.get(rows.get(2))).equals("        return "+m.group(5)+".read()"))return null;
  }else return null;
  String literal=m.group(2),quote=m.group(1);if(!safePath(literal))return null;
  String old=lines.get(line);lines.set(line,old.substring(0,m.start(1))+"Path(__file__).resolve().parent / "+quote+literal+quote+old.substring(m.end(2)+1));
  if(!imported)lines.add(at,"from pathlib import Path"+(lines.get(at).endsWith("\r\n")?"\r\n":"\n"));
  StringBuilder b=new StringBuilder();for(String x:lines)b.append(x);return new Shape(literal,b.toString(),line+1);
 }
 static final class Result {String path,target,next,answer,marker;Result(String p,String t,String n,int line){path=p;target=t;next=n;answer="W "+p+":"+line+" odczyt zależy od katalogu uruchomienia. Potwierdziłem jedyny lokalny plik "+t+" obok skryptu lub w jego podkatalogu. Ścieżka oparta na położeniu skryptu uniezależnia odczyt od katalogu roboczego; nie zmienia trybu ani kodowania. Kontrola statyczna, nie uruchomiłem projektu.";}}
 static Result select(Map<String,String> sources,Set<String> paths){
  for(String p:paths)if(p.equals("pathlib.py")||p.endsWith("/pathlib.py")||p.equals("pathlib/__init__.py")||p.endsWith("/pathlib/__init__.py"))return null;
  Result result=null;
  for(Map.Entry<String,String> e:new TreeMap<>(sources).entrySet()){
   Shape s=shape(e.getValue());if(s==null)continue;String p=e.getKey(),t=p.substring(0,p.lastIndexOf('/')+1)+s.path;
   if(!safePath(t)||!paths.contains(t))continue;int count=0;for(String q:paths)if(q.equals(s.path)||q.endsWith("/"+s.path))count++;if(count!=1)continue;
   if(result!=null)return null;result=new Result(p,t,s.next,s.line);
  }return result;
 }
}
