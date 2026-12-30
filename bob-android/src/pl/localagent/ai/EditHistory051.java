package pl.localagent.ai;
import java.text.Normalizer;
import java.util.*;
import org.json.*;
/** Only historical receipts for successful, verified individual file writes. */
final class EditHistory051{
 static final int MAX_ROWS=30;
 static boolean requested(String text){
  String t=Normalizer.normalize(text.toLowerCase(Locale.ROOT).replace('ł','l'),Normalizer.Form.NFKD).replaceAll("\\p{M}","").trim().replaceAll("(?<![ .!?])[ .!?]+$","");
  return t.matches("(?:prosze )?(?:pokaz|wyswietl|podaj) (?:mi )?(?:historie zmian|historie poprawek|historie zmian projektu|ostatnie zapisane zmiany)");
 }
 static JSONArray append(JSONArray old,String project,String path,String operation,String created)throws Exception{
  if(!Arrays.asList("save","undo").contains(operation)||path.isEmpty()||path.length()>512||path.contains("\n")||path.contains("\r"))throw new IllegalArgumentException("Nieprawidłowe potwierdzenie.");
  JSONArray rows=new JSONArray();for(int i=Math.max(0,old.length()-(MAX_ROWS-1));i<old.length();i++)rows.put(old.getJSONObject(i));
  rows.put(new JSONObject().put("project",project).put("path",path).put("operation",operation).put("created",created));return rows;
 }
 static String summary(JSONArray rows,String project){
  StringBuilder out=new StringBuilder("Ostatnie potwierdzone pojedyncze zmiany w projekcie:");int count=0;
  for(int i=rows.length()-1;i>=0&&count<10;i--){
   JSONObject row=rows.optJSONObject(i);if(row==null||!project.equals(row.optString("project")))continue;
   out.append("\n• ").append(row.optString("created")).append(" — ").append("undo".equals(row.optString("operation"))?"cofnięto":"zapisano").append(": ").append(row.optString("path"));count++;
  }
  return count==0?"Nie ma zapisanej historii potwierdzonych pojedynczych zmian w tym projekcie. Historia zaczyna się od tej wersji Boba.":out.append("\nTo potwierdzenia zapisu z czasu wykonania, nie aktualny stan plików. Nie uruchamiałem projektu.").toString();
 }
}
