package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class FileSelection067{
 static final String HOLD="Najpierw wyszukaj plik według nazwy w bieżącym projekcie. Wybierz numer z pełnej listy wyszukiwania.",STALE="Lista plików zmieniła się albo nie jest kompletna. Wyszukaj nazwę ponownie; nie wybieram starego numeru.",BAD="Wybierz dokładnie jeden numer pliku z pokazanej listy. Nie wykonuję dodatkowych działań.";
 static final List<String> WORDS=Arrays.asList("pierwszy","drugi","trzeci","czwarty","piaty","szosty","siodmy","osmy","dziewiaty","dziesiaty");
 static final String NUM="[1-9]|10|"+String.join("|",WORDS);
 static final Pattern EXACT=Pattern.compile("^(?:teraz |a teraz )?(?:wybierz|wybieram) (?:(?:plik(?: nr| numer)?) ("+NUM+")|("+NUM+") plik)$");
 static final Pattern INVALID=Pattern.compile("^(?:(?:teraz|a teraz) )?(?:wybierz|wybieram) (?:plik (?:nr|numer)|(?:"+String.join("|",WORDS)+") plik)\\b");
 static Integer request(String text){
  if(text==null||text.length()>200)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceFirst("[ .!?]+$","");
  Matcher m=EXACT.matcher(t);if(m.matches()){String v=m.group(1)==null?m.group(2):m.group(1);return v.matches("[0-9]+")?Integer.parseInt(v):WORDS.indexOf(v)+1;}
  return INVALID.matcher(t).lookingAt()?0:null;
 }
 static JSONObject evidence(String project,String name,FileLocator056.Result found)throws Exception{
  JSONObject a=new JSONObject().put("kind","project_read").put("project",project).put("located_path",found.path==null?JSONObject.NULL:found.path);
  if(!found.candidates.isEmpty())a.put("locator_name067",name).put("locator_candidates067",new JSONArray(found.candidates));return a;
 }
 static List<String> candidates(JSONObject a,String project){
  if(a==null||!"project_read".equals(a.optString("kind"))||!project.equals(a.optString("project")))return null;
  String name=a.optString("locator_name067");if(!name.equals(FileLocator056.request("Znajdź plik "+name)))return null;
  JSONArray arr=a.optJSONArray("locator_candidates067");if(arr==null||arr.length()<2||arr.length()>10)return null;
  List<String> out=new ArrayList<>();for(int i=0;i<arr.length();i++){String p=arr.optString(i,"");if(p.isEmpty())return null;out.add(p);}return out;
 }
 static String answer(int index,String path){
  return "Wybrano plik nr "+index+": "+path+". Potwierdziłem ponownie listę nazw, bez odczytu treści i zmian. Możesz napisać „Pokaż ten plik”."+(path.toLowerCase(Locale.ROOT).matches(".*\\.(json|gd|py)$")?" Możesz też napisać „Zdiagnozuj znaleziony plik”.":"");
 }
}
