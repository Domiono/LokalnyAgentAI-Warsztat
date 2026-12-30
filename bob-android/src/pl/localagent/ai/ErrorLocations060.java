package pl.localagent.ai;
import java.io.*;
import java.util.*;
import java.util.regex.*;
import java.nio.*;
import java.nio.charset.*;
import org.json.*;

final class ErrorLocations060{
 static final String BAD="Podaj zwykły fragment komunikatu z projektu (2–120 znaków), bez haseł, tokenów i prywatnych identyfikatorów.";
 static final String MISSING="Najpierw znajdź komunikat w wybranym projekcie. Np. „Znajdź komunikat błędu Brak pliku w projekcie”.";
 static final String CHANGED="Plik zmienił się od wyszukiwania. Znajdź komunikat ponownie.";
 static String request(String text){
  Matcher m=Pattern.compile("(?iu)(?:(?:bob[,:]?|proszę|prosze)\\s+)*(?:czy\\s+)?(?:(?:możesz|mozesz)\\s+(?:mi\\s+)?)?(?:znajdź|znajdz|odszukaj|zlokalizuj|znaleźć|znalezc)\\s+(?:mi\\s+)?(?:komunikat(?:\\s+błędu|\\s+bledu)?|tekst)\\s+(.+?)\\s+w\\s+projekcie[?!]?").matcher(text.trim());
  if(!m.matches())return null;String q=m.group(1).trim();for(String[] pair:new String[][]{{"\"","\""},{"„","”"},{"“","”"},{"'","'"}})if(q.length()>=2&&q.startsWith(pair[0])&&q.endsWith(pair[1])){q=q.substring(1,q.length()-1).trim();break;}return q;
 }
 static Integer selection(String text){
  Matcher m=Pattern.compile("(?iu)(?:pokaż|pokaz|otwórz|otworz|odczytaj)\\s+(?:miejsce|wynik z projektu|wynik kodu)\\s+(?:nr\\.?\\s*)?([0-9]{1,2})[?!]?").matcher(text.trim());if(m.matches())return Integer.parseInt(m.group(1));
  m=Pattern.compile("(?iu)(?:pokaż|pokaz|otwórz|otworz|odczytaj)\\s+(pierwszy|drugi|trzeci|czwarty|piąty|piaty)\\s+(?:wynik z projektu|wynik kodu)[?!]?").matcher(text.trim());
  if(!m.matches())return null;return Arrays.asList("pierwszy","drugi","trzeci","czwarty","piaty").indexOf(NaturalChat.fold(m.group(1)))+1;
 }
 static boolean safe(String q){try{return q.length()>=2&&q.length()<=120&&ProjectReadPolicy.scrub(q).equals(q)&&PublicSearchPolicy.check(q).equals(q)&&!Pattern.compile("[\\p{Cc}]").matcher(q).find();}catch(Exception e){return false;}}
 static ProjectContext059.Result find(JSONObject data,String project)throws Exception{
  JSONArray matches=data.getJSONArray("matches"),rows=new JSONArray();List<JSONObject> verified=new ArrayList<>();
  for(int i=0;i<matches.length();i++){JSONObject row=matches.getJSONObject(i);if(!(row.opt("line") instanceof Integer)||!row.optString("sha").matches("[a-f0-9]{64}"))continue;verified.add(new JSONObject().put("path",row.getString("path")).put("line",row.getInt("line")).put("sha",row.getString("sha")));}
  verified.sort((l,r)->{int cmp=l.optString("path").compareTo(r.optString("path"));return cmp!=0?cmp:Integer.compare(l.optInt("line"),r.optInt("line"));});
  int total=verified.size();for(int i=0;i<Math.min(12,total);i++)rows.put(verified.get(i));
  StringBuilder out=new StringBuilder("Znalezione miejsca komunikatu w kodzie: "+total+". Sprawdzone pliki: "+data.getInt("scanned")+". To dosłowne dopasowania tekstu, nie diagnoza przyczyny.");
  for(int i=0;i<rows.length();i++){JSONObject row=rows.getJSONObject(i);String path=row.getString("path").replaceAll("[\\p{Cc}\\p{Cf}]","?");out.append("\n• ").append(i+1).append(". ").append(path.substring(0,Math.min(200,path.length()))).append(":").append(row.getInt("line"));}
  if(data.optBoolean("truncated")||data.optInt("skipped")>0||total>12)out.append("\nWyszukiwanie ograniczone; nie sprawdzono całego projektu.");
  if(rows.length()>0)out.append("\nNapisz np. „Pokaż miejsce 1”, aby odczytać otaczające wiersze z tej wersji pliku.");
  return new ProjectContext059.Result(out.toString(),rows.length()==0?null:new JSONObject().put("kind","project_read").put("scope","error_locations060").put("project",project).put("locations",rows));
 }
 static ProjectContext059.Result show(ProjectContext059.Read read,String project,JSONObject a,int index){
  if(a==null||!"project_read".equals(a.optString("kind"))||!"error_locations060".equals(a.optString("scope"))||!project.equals(a.optString("project"))||a.optJSONArray("locations")==null)return new ProjectContext059.Result(MISSING,null);
  JSONArray rows=a.optJSONArray("locations");if(index<1||index>Math.min(12,rows.length()))return new ProjectContext059.Result("Nie ma takiego miejsca na liście.",a);
  try{
   JSONObject row=rows.getJSONObject(index-1);String path=row.getString("path");int line=row.getInt("line");
   byte[] raw=read.file(path);if(raw.length>80000||!ArtifactPhoto.sha(raw).equals(row.getString("sha")))return new ProjectContext059.Result(CHANGED,null);
   String code=StandardCharsets.UTF_8.newDecoder().decode(ByteBuffer.wrap(raw)).toString();String[] lines=code.split("\\r\\n|\\r|\\n",-1);
   if(line<1||line>lines.length||!ProjectReadPolicy.scrub(lines[line-1]).equals(lines[line-1]))throw new IOException(CHANGED);
   ProjectContext059.Result r=ProjectContext059.run(new ProjectContext059.Request("range",path,Math.max(1,line-3),line+4),null,project,v->raw);
   if(r.anchor==null||r.anchor.optInt("first")>line||r.anchor.optInt("last")<line)throw new IOException(CHANGED);
   r.anchor.put("error_line060",line).put("error_sha060",row.getString("sha"));return new ProjectContext059.Result("Wybrane miejsce "+index+", wiersz komunikatu "+line+".\n"+r.answer,r.anchor);
  }catch(Exception e){return new ProjectContext059.Result(CHANGED,null);}
 }
}
