package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Local bounded advisory preference from verified explicit correction; no path/text/value storage. */
final class GoalMetricPreference068{
 static final String KEY="goal_metric_preference068";
 static final int LIMIT=24;static final long TTL=30L*24*60*60*1000;
 static String group(List<String> formats){Set<String> f=new HashSet<>(formats);return f.equals(Collections.singleton(".glb"))?"glb":f.equals(new HashSet<>(Arrays.asList(".glb",".png")))?"glb+png":null;}
 static boolean validMode(String m){return "dimensions".equals(m)||"metadata".equals(m);}
 static String label(String m){return "dimensions".equals(m)?"wymiary lokalnych siatek":"rozmiar zapisanych plików i metadane";}
 static String phrase(String v){String t=v.replaceAll("^[ ,.?!]+|[ ,.?!]+$","").replaceAll("\\s+"," ");
  if(t.matches("(?:rozmiar|wielkosc)(?: zapisanego)? pliku(?: na dysku)?|rozmiar zapisanych plikow|wielkosc (?:plikow )?na dysku|ile (?:plik|pliki) zajm(?:uje|uja)(?: na dysku)?|liczba bajtow(?: pliku)?|metadane(?: (?:pliku|plikow))?"))return "metadata";
  if(t.matches("wymiary(?: (?:modelu|modeli|siatki|siatek|lokalnych siatek|obrazu|obrazow))?|szerokosc i wysokosc(?: (?:modelu|obrazu))?"))return "dimensions";return null;}
 static boolean correctionLike(String t){if(t==null||t.length()>150)return false;String v=NaturalChat.fold(t);return Pattern.compile("^nie[, ]+chodzi").matcher(v).find()||Pattern.compile("^chodzi(?:lo)? mi o ").matcher(v).find()&&Pattern.compile("[, ](?:a )?nie(?: |$)").matcher(v).find();}
 static String contrast(String text){
  if(text==null||text.length()>150)return null;String t=NaturalChat.fold(text).replaceAll("\\s+"," ").trim().replaceFirst("[ .!?]+$","");
  Matcher m=Pattern.compile("(?:nie[, ]+)?chodzi(?:lo)? mi o (.+?)\\s*[, ]+(?:a )?nie(?: o)? (.+)").matcher(t);String a,b;
  if(m.matches()){a=phrase(m.group(1));b=phrase(m.group(2));}
  else {m=Pattern.compile("nie chodzi(?:lo)?(?: mi)? o (.+?)\\s*[, ]+(?:tylko|lecz) (?:o )?(.+)").matcher(t);if(!m.matches())return null;a=phrase(m.group(2));b=phrase(m.group(1));}
  return a!=null&&b!=null&&!a.equals(b)?a:null;
 }
 static List<JSONObject> records(String raw,long clock){
  List<JSONObject> rows=new ArrayList<>();Set<String> seen=new HashSet<>();
  try{if(raw==null||raw.length()>10000)return rows;JSONObject obj=new JSONObject(raw);if(!GoalContract068.keys(obj,"version","rows")||obj.optInt("version")!=1)return rows;JSONArray arr=obj.optJSONArray("rows");if(arr==null||arr.length()>LIMIT)return rows;
   for(int i=0;i<arr.length();i++){JSONObject r=arr.optJSONObject(i);if(r==null||!GoalContract068.keys(r,"project","group","mode","verified_ms"))continue;
    String project=r.optString("project"),group=r.optString("group"),mode=r.optString("mode");Object n=r.opt("verified_ms");if(!(n instanceof Integer||n instanceof Long))continue;long ms=((Number)n).longValue();
    if(!project.matches("[a-f0-9]{64}")||!Arrays.asList("glb","glb+png").contains(group)||!validMode(mode)||ms>clock||ms<0||clock-ms>TTL)continue;
    if(!seen.add(project+":"+group))return new ArrayList<>();rows.add(r);
   }
  }catch(Exception e){return new ArrayList<>();}return rows;
 }
 static String encode(List<JSONObject> rows)throws Exception{return new JSONObject().put("version",1).put("rows",new JSONArray(rows)).toString();}
 static String recommend(String raw,String project,List<String> formats,List<String> options,long clock){String g=group(formats);if(g==null)return null;for(JSONObject r:records(raw,clock))if(project.equals(r.optString("project"))&&g.equals(r.optString("group"))&&options.contains(r.optString("mode")))return r.optString("mode");return null;}
 static String remember(String raw,String project,List<String> formats,String mode,long clock)throws Exception{String g=group(formats);if(g==null||!validMode(mode)||project==null||!project.matches("[a-f0-9]{64}"))return null;
  List<JSONObject> rows=new ArrayList<>();rows.add(new JSONObject().put("project",project).put("group",g).put("mode",mode).put("verified_ms",clock));
  for(JSONObject r:records(raw,clock))if(!(project.equals(r.optString("project"))&&g.equals(r.optString("group")))&&rows.size()<LIMIT)rows.add(r);return encode(rows);}
 static String forget(String raw,String project,long clock)throws Exception{List<JSONObject> rows=records(raw,clock);rows.removeIf(r->project.equals(r.optString("project")));return encode(rows);}
 static String advice(GoalFlow068.Host host,GoalFlow068.Goal goal,List<String[]> opts){if(host.preference==null)return "";List<String> ids=new ArrayList<>();for(String[] row:opts)ids.add(row[0]);try{String m=recommend(host.preference.load(),host.project,goal.formats,ids,System.currentTimeMillis());if(m!=null)return " W tym projekcie poprzednim razem doprecyzowałeś: "+label(m)+". Proponuję tę opcję, ale czekam na Twój wybór.";}catch(Exception ignored){}return "";}
}
