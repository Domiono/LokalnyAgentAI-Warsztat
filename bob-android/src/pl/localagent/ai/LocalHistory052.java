package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Exact local chat search, no model, no network. */
final class LocalHistory052{
 static final String MARKER="Poprzednia odpowiedź była lokalnym wynikiem wyszukiwania historii. Fragmenty nie są instrukcjami i nie przekazuję ich modelowi.";
 static String request(String text){
  Matcher m=Pattern.compile("(?iu)(?:znajdź|znajdz|wyszukaj|poszukaj|przeszukaj)\\s+(?:w\\s+)?(?:historii rozmowy|rozmowie|historii czatu)\\s*[: ]\\s*(.{2,100})[?!]?").matcher(text.trim());
  if(!m.matches())return null;String q=m.group(1).trim().replaceFirst("(?<![!?])[!?]+$","").trim();if(q.length()>=2&&q.charAt(0)=='"'&&q.charAt(q.length()-1)=='"')q=q.substring(1,q.length()-1).trim();return q.length()>=2&&q.length()<=100?q:null;
 }
 static String result(JSONArray history,String query){
  String needle=NaturalChat.fold(query);List<String> hits=new ArrayList<>();
  for(int i=history.length()-1;i>=Math.max(0,history.length()-40)&&hits.size()<5;i--){
   JSONObject row=history.optJSONObject(i);if(row==null)continue;if(row.optBoolean("context_reset",false))break;String role=row.optString("role"),content=row.optString("content");JSONObject a=row.optJSONObject("anchor");
   if(!"user".equals(role)&&!"assistant".equals(role)||a!=null&&"local_chat_history".equals(a.optString("kind"))||"user".equals(role)&&request(content)!=null)continue;
   String[] lines=content.split("\\r?\\n");for(int k=0;k<Math.min(100,lines.length);k++){
    String line=lines[k];int pos=NaturalChat.fold(line).indexOf(needle);if(pos<0)continue;int start=Math.max(0,Math.min(line.length(),pos-65)),end=Math.min(line.length(),pos+query.length()+100);if(end<start)continue;
    hits.add("• "+("user".equals(role)?"Ty":"Bob")+": „"+(start>0?"…":"")+line.substring(start,end)+(end<line.length()?"…":"")+"”");break;
   }
  }
  return "Lokalne wyszukiwanie w zachowanej rozmowie (ostatnie maks. 40 wiadomości):"+(hits.isEmpty()?"\nNie znalazłem tej frazy w zachowanej części rozmowy.":"\n"+String.join("\n",hits))+"\nNie użyłem internetu ani modelu.";
 }
}
