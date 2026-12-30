package pl.localagent.ai;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.util.regex.*;
import org.json.*;
/** Bound a saved declaration to project and source digest; read only a brief excerpt. */
final class SymbolPreview054 {
 static Integer request(String text){
  Matcher m=Pattern.compile("(?iu)(?:pokaż|pokaz|odczytaj)\\s+(?:funkcję|funkcje|definicję|definicje)\\s+(?:nr\\.?\\s*)?([0-9]{1,2})[?!]?").matcher(text.trim());
  if(m.matches())return Integer.parseInt(m.group(1));
  if(text.trim().matches("(?iu)(?:pokaż|pokaz|odczytaj)\\s+(?:tę|te|tą|ta)\\s+funkcj(?:ę|e)[?!]?"))return 0;
  return null;
 }
 static boolean valid(JSONObject a,String project){return a!=null&&"project_read".equals(a.optString("kind"))&&project.equals(a.optString("project"))&&a.optJSONArray("symbol_candidates")!=null;}
 static int indent(String s){int i=0;while(i<s.length()&&(s.charAt(i)==' '||s.charAt(i)=='\t'))i++;return i;}
 static String preview(ProjectAudit052.Reader reader,JSONObject anchor,String project,int index){
  if(!valid(anchor,project))return "Najpierw wyszukaj deklarację funkcji w wybranym projekcie.";
  JSONArray rows=anchor.optJSONArray("symbol_candidates");
  if(index==0){if(rows.length()!=1)return "Wybierz numer funkcji z listy albo ponów wyszukiwanie.";index=1;}
  if(index<1||index>Math.min(12,rows.length()))return "Nie ma takiego numeru na liście deklaracji.";
  try{
   JSONObject item=rows.getJSONObject(index-1);String path=item.getString("path");int line=item.getInt("line");byte[] raw=ProjectAudit052.read(reader,path);
   if(!ProjectAudit052.hash(raw).equals(item.getString("sha")))return "Plik zmienił się od wyszukiwania. Wyszukaj funkcję ponownie.";
   String source=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();
   if(source.startsWith("\ufeff"))source=source.substring(1);
   if(source.contains("-----BEGIN ")&&source.contains("PRIVATE KEY-----"))throw new IllegalArgumentException();
   String[] lines=source.split("\\r\\n|\\r|\\n",-1);
   if(line<1||line>lines.length)throw new IllegalArgumentException();
   int base=indent(lines[line-1]),end=line;
   for(int i=line;i<Math.min(lines.length,line+11);i++){String r=lines[i];if(!r.trim().isEmpty()&&indent(r)<=base)break;end=i+1;}
   StringBuilder b=new StringBuilder("Podgląd deklaracji nr "+index+": "+ProjectAudit052.label(path)+":"+line+" (do 12 wierszy, bez zmian).");
   for(int i=line-1;i<end;i++){String r=ProjectReadPolicy.scrub(lines[i]);b.append("\n").append(i+1).append(": ").append(r.substring(0,Math.min(180,r.length())));}
   return b.append("\nOgraniczony odczyt, nie pełna analiza funkcji.").toString();
  }catch(Exception e){return "Nie potwierdziłem zapisanego położenia deklaracji. Wyszukaj funkcję ponownie.";}
 }
}
