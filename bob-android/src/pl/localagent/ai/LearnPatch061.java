package pl.localagent.ai;
import java.util.*;
import org.json.*;
final class LearnPatch061{
 static final String TASK="Godot: brakujący zasób w skrypcie";
 static final String LESSON="Sprawdź jedyne jawne odwołanie i jedyną ścieżkę o tej samej nazwie. Po zatwierdzeniu porównaj bajty; nie wnioskuj o działaniu Godot.";
 static final String SOURCE="Verified Godot resource edit";
 static final String BAD="Nie zapisałem doświadczenia. Potrzebuję ostatniej potwierdzonej i nadal aktualnej poprawki brakującego zasobu w skrypcie Godot.";
 static final String SAVED="Zapisałem lokalne doświadczenie z potwierdzonej poprawki zasobu Godot. Zapamiętałem zasadę, nie ścieżki ani kod. Potwierdziłem bajty i odwołanie, nie działanie gry. To nie jest trening wag.";
 static final String EXISTS="To sprawdzone doświadczenie jest już zapisane. Nie dubluję wpisu.";
 static boolean requested(String text){
  String t=NaturalChat.fold(text).replaceAll("\\s+"," ").replaceAll("[ .!?]+$","").replaceFirst("^(?:bob,? |prosze )+","");
  return Arrays.asList("zapamietaj ostatnia poprawke jako doswiadczenie","zapamietaj te poprawke jako doswiadczenie","zapisz doswiadczenie z ostatniej poprawki","wyciagnij wniosek z ostatniej poprawki").contains(t);
 }
 static boolean exists(JSONArray rows){
  for(int i=Math.max(0,rows.length()-50);i<rows.length();i++){
   JSONObject r=rows.optJSONObject(i),e=r==null?null:r.optJSONObject("evidence");
   if(e!=null&&TASK.equals(r.optString("task"))&&LESSON.equals(r.optString("lesson"))&&SOURCE.equals(e.optString("source"))&&"success".equals(e.optString("result")))return true;
  }return false;
 }
 static JSONArray add(JSONArray rows)throws Exception{
  JSONArray recent=new JSONArray();for(int i=Math.max(0,rows.length()-49);i<rows.length();i++)recent.put(rows.get(i));
  recent.put(new JSONObject().put("task",TASK).put("lesson",LESSON).put("evidence",new JSONObject().put("source",SOURCE).put("result","success").put("proof","exact_bytes_unique_literal")));return recent;
 }
}
