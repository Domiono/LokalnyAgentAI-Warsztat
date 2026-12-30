package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
final class LearningReport056{
 static String request(String text){
  String t=NaturalChat.fold(text.trim()).replaceFirst("(?<![ ?!.])[ ?!.]+$","");
  if(Arrays.asList("czego sie nauczyles","czego sie juz nauczyles","czego sie nauczyles podczas pracy","pokaz doswiadczenia","pokaz sprawdzone doswiadczenia").contains(t))return "";
  Matcher m=Pattern.compile("(?:pokaz|przypomnij) (?:sprawdzone )?doswiadczenia (?:o|dotyczace|zwiazane z) (.{2,80})").matcher(t);return m.matches()?m.group(1).trim():null;
 }
 private static final Pattern INVISIBLE = Pattern.compile("[\\p{Cc}\\p{Cf}]");
 private static final Pattern SPACES = Pattern.compile("[\\s\\p{Z}]+");
 private static final Pattern EMAIL = Pattern.compile("(?iu)[\\p{L}\\p{N}_.+-]+@[\\p{L}\\p{N}_.-]+\\.[a-z]{2,}");
 private static final Pattern SECRET = Pattern.compile(
     "(?i)(?:secret|credential|private_key|api[_-]?key)\\s*[\"']?\\s*[:=]");

 private static boolean sensitive(String text) {
     return PersonalMemory.sensitive(text) || SECRET.matcher(text).find()
             || (text.indexOf('@') >= 0 && EMAIL.matcher(text).find());
 }

 static String safe(String text) {
     if (text == null) return "[ukryty wpis]";
     // Inspect the entire value, including any text outside the display limit.
     // A zero-width character must not split an address or credential label.
     String joined = INVISIBLE.matcher(text).replaceAll("");
     String visible = SPACES.matcher(INVISIBLE.matcher(text).replaceAll(" ")).replaceAll(" ").trim();
     if (visible.isEmpty() || sensitive(visible) || (!joined.equals(visible) && sensitive(joined)))
         return "[ukryty wpis]";
     int end = Math.min(visible.length(), 180);
     if (Character.isHighSurrogate(visible.charAt(end-1))) --end;
     return visible.substring(0, end);
 }
 static Set<String> words(String text){Set<String> result=new HashSet<>();Matcher m=Pattern.compile("[a-z0-9]{2,}").matcher(NaturalChat.fold(text));while(m.find())result.add(m.group());return result;}
 static String report(JSONArray lessons,String q){
  Set<String> terms=words(q);int verified=0,manual=0,matched=0;List<String> rows=new ArrayList<>();
  for(int i=lessons.length()-1;i>=Math.max(0,lessons.length()-50);i--){
   JSONObject row=lessons.optJSONObject(i),e=row==null?null:row.optJSONObject("evidence");if(e==null||!"success".equals(e.optString("result"))){manual++;continue;}
   String task=safe(row.optString("task","")),lesson=safe(row.optString("lesson",""));if(task.equals("[ukryty wpis]")||lesson.equals("[ukryty wpis]"))continue;
   verified++;if(!words(task+" "+lesson).containsAll(terms))continue;matched++;if(rows.size()<5)rows.add("• "+task+": "+lesson);
  }
  StringBuilder out=new StringBuilder("Zapisane sprawdzone doświadczenia (ostatnie maks. 50): "+verified+". Wnioski bez potwierdzonego wyniku: "+manual+".");
  if(!q.isEmpty())out.append("\nDopasowane doświadczenia: ").append(matched).append(".");
  for(String row:rows)out.append("\n").append(row);
  if(matched==0)out.append("\nNie mam pasujących potwierdzonych doświadczeń.");
  return out.append("\nTo lokalna pamięć wyników, nie trening wag modelu. Nie pobierałem ani nie wysyłałem danych.").toString();
 }
}
