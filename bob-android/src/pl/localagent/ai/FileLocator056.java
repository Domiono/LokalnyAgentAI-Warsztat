package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class FileLocator056{
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:gdzie (?:jest|znajduje się|znajduje sie)|znajdź|znajdz|zlokalizuj)\\s+plik\\s+([A-Za-z0-9_-][A-Za-z0-9_.-]{0,119}\\.(?:py|js|ts|json|java|kt|cpp|h|c|cs|gd|md|txt|toml|html|css|yaml|yml))[?!]?").matcher(text.trim());if(!m.matches()||m.group(1).toLowerCase(Locale.ROOT).matches(".*(?:secret|credential|password|token|private_key).*"))return null;return m.group(1);}
 static boolean follow(String text){String t=NaturalChat.fold(text.trim()).replaceFirst("(?<![ ?!.])[ ?!.]+$","");return Arrays.asList("zdiagnozuj znaleziony plik","sprawdz co jest nie tak w znalezionym pliku","sprawdz ten znaleziony plik").contains(t);}
 static final class Result{final String text,path;final List<String> candidates;Result(String t,String p){this(t,p,Collections.emptyList());}Result(String t,String p,List<String> c){text=t;path=p;candidates=c;}}
 static Result locate(JSONArray paths,boolean limited,String name){
  SortedSet<String> hits=new TreeSet<>();for(int i=0;i<paths.length();i++){String p=paths.optString(i,"");if(p.substring(p.lastIndexOf('/')+1).equalsIgnoreCase(name))hits.add(p);}
  StringBuilder b=new StringBuilder("Znalezione dokładne nazwy pliku: "+hits.size()+".");int n=0;
  for(String p:hits){if(n++>=10)break;String row=p.replaceAll("[\\p{Cntrl}\\p{Cf}]","?");b.append("\n• ").append(n).append(". ").append(row.substring(0,Math.min(row.length(),200)));}
  if(limited||hits.size()>10)b.append("\nSpis ograniczony; nie mogę potwierdzić jednoznaczności całego projektu.");
  String one=hits.size()==1&&!limited?hits.first():null;
  if(one!=null){b.append("\nJest jeden plik w sprawdzonym spisie.");if(one.toLowerCase(Locale.ROOT).matches(".*\\.(json|gd|py)$"))b.append(" Możesz napisać „Zdiagnozuj znaleziony plik”.");}
  List<String> candidates=new ArrayList<>();
  if(one==null&&hits.size()>1){
   b.append("\nWybierz dokładną ścieżkę, nie zgaduję pliku.");
   boolean safe=!limited&&hits.size()<=10;for(String p:hits){if(!p.matches("[A-Za-z0-9_./ -]{1,200}"))safe=false;for(String part:p.split("/",-1))if(part.isEmpty()||part.startsWith("."))safe=false;}
   if(safe){candidates.addAll(hits);b.append(" Możesz też napisać „Wybierz plik nr 2”.");}
  }
  return new Result(b.append("\nSprawdziłem nazwy, bez odczytu treści i zmian.").toString(),one,candidates);
 }
 static String selected(JSONObject a,String project){
  if(a==null||!"project_read".equals(a.optString("kind"))||!project.equals(a.optString("project")))return null;
  String p=a.optString("located_path","");return p.toLowerCase(Locale.ROOT).matches(".*\\.(json|gd|py)$")?p:null;
 }
}
