package pl.localagent.ai;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Explicit local chat export; no model, network or attachment reads. */
final class ConversationExport055 {
 static final String HEADER="Bob AI — lokalny zapis rozmowy (TXT)\nOstatnie maks. 40 wiadomości z bieżącego kontekstu. Bez załączników i historii przed zmianą kontekstu. Możliwe skrócenie i maskowanie danych dostępowych; sprawdź przed udostępnieniem.\n";
 static final int LIMIT=11000;
 static boolean requested(String text){return Arrays.asList("zapisz rozmowe jako txt","zapisz czat jako txt","eksportuj rozmowe jako txt","zapisz ostatnia rozmowe jako txt").contains(NaturalChat.fold(text).replaceFirst("(?<![ .?!])[ .?!]+$",""));}
 static String safeText(String content){
  if(Pattern.compile("(?is)-----BEGIN [^\\n]{0,80}PRIVATE KEY-----").matcher(content).find())return "[ukryto wiadomość mogącą zawierać klucz prywatny]";
  List<String> lines=new ArrayList<>();
  Pattern access=Pattern.compile("(?iu)\\bBearer\\s+\\S+|(?:password|haslo|hasło|token|api[_ .-]?key|secret)\\s+\\S+");
  for(String line:content.split("\\r\\n|\\r|\\n",-1)){
   if(access.matcher(line).find())line="[ukryto wiersz mogący zawierać dane dostępowe]";else line=ProjectReadPolicy.scrub(line);
   lines.add(line.replaceAll("[\\x00-\\x08\\x0b\\x0c\\x0e-\\x1f\\x7f]","?"));
  }
  String result=String.join("\n",lines);
  if(result.length()<=1200)return result;
  int end=1200;if(Character.isHighSurrogate(result.charAt(end-1)))end--;
  return result.substring(0,end)+"… [skrócono]";
 }
 static String report(JSONArray history){
  List<String> out=new ArrayList<>();int size=HEADER.length();boolean limited=false;
  for(int i=history.length()-1;i>=Math.max(0,history.length()-40);i--){
   JSONObject row=history.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset",false))break;
   String role=row.optString("role");Object raw=row.opt("content");if(!Arrays.asList("user","assistant").contains(role)||!(raw instanceof String))continue;
   String content=(String)raw;
   if(i>0&&"assistant".equals(role)&&Arrays.asList("Usunąłem tę informację z pamięci. Historia rozmowy jest osobna.","Usunąłem zapamiętane informacje. Historia rozmowy jest osobna.").contains(content)){
    JSONObject prev=history.optJSONObject(i-1);PersonalMemory.Command c=prev!=null&&"user".equals(prev.optString("role"))?PersonalMemory.command(prev.optString("content")):null;
    if(c!=null&&Arrays.asList("forget","clear").contains(c.action))break;
   }
   JSONObject a=row.optJSONObject("anchor");if(a!=null&&"conversation_export".equals(a.optString("kind"))||"user".equals(role)&&requested(content))continue;
   if("user".equals(role)){PersonalMemory.Command c=PersonalMemory.command(content);if(c!=null&&PersonalMemory.commandSensitive(c))continue;}
   String line=("user".equals(role)?"\nTy: ":"\nBob: ")+safeText(content)+"\n";
   if(size+line.length()+80>LIMIT){limited=true;break;}out.add(line);size+=line.length();
  }
  if(out.isEmpty())return null;Collections.reverse(out);
  return HEADER+(limited?"[Starsze wiadomości pominięto z powodu limitu.]\n":"")+String.join("",out);
 }
 static String valid(JSONObject a){
  if(a==null||!"conversation_export".equals(a.optString("kind"))||!(a.opt("report") instanceof String))return null;
  String data=a.optString("report");return data.startsWith(HEADER)&&data.length()<=LIMIT&&data.getBytes(StandardCharsets.UTF_8).length<=48000?data:null;
 }
}
