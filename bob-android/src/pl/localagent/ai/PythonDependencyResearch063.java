package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class PythonDependencyResearch063{
 static final String BAD="Nie potwierdziłem deklaracji zależności Python. Wybierz folder projektu i istniejący plik startowy .py oraz requirements.txt.";
 static final Map<String,String> KNOWN=new HashMap<>();
 static{KNOWN.put("PIL","Pillow");KNOWN.put("yaml","PyYAML");KNOWN.put("cv2","opencv-python");KNOWN.put("bs4","beautifulsoup4");KNOWN.put("sklearn","scikit-learn");}
 static String request(String t){Matcher m=Pattern.compile("(?iu)(?:sprawdź|sprawdz)\\s+(?:brakujące|brakujace)\\s+biblioteki\\s+(?:Python\\s+)?dla\\s+([A-Za-z0-9_./-]{1,140}\\.py)\\s+w\\s+PyPI[?!]?").matcher(t.trim());return m.matches()?m.group(1):null;}
 static class Result{String answer;JSONObject search;Result(String a,JSONObject s){answer=a;search=s;}}
 static Result lookup(Set<String> unknown)throws Exception{
  TreeSet<String> listed=new TreeSet<>(String.CASE_INSENSITIVE_ORDER);int held=0;for(String v:unknown)if(KNOWN.containsKey(v))listed.add(KNOWN.get(v));else held++;
  JSONArray links=new JSONArray();int tried=0;
  for(String name:listed){if(tried>=2)break;tried++;
   try{JSONArray rows=PypiInfo059.run(name).getJSONArray("links");if(rows.length()!=1||!rows.getJSONObject(0).getString("url").equals("https://pypi.org/project/"+PypiInfo059.check(name)+"/"))throw new IOException("metadata");links.put(rows.getJSONObject(0));}
   catch(PublicWeb.RateLimit e){break;}catch(Exception e){continue;}
  }
  String answer="Znane brakujące deklaracje: "+listed.size()+"; potwierdzono w PyPI "+links.length()+"/"+tried+"; bez odczytu "+(listed.size()-tried)+"; nierozpoznane importy pominięte "+held+".";
  JSONObject result=new JSONObject().put("query","znane publiczne aliasy zależności Python").put("provider","PyPI — metadane publicznego wydania").put("links",links);
  return new Result(answer,result);
 }
}
