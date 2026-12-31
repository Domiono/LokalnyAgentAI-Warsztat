package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.json.*;
/** Existing visible body/section extraction only; no PDF or executable document parser. */
final class HtmlDocument068 {
 static final String KEY="html_document068";static final int MAX=64;
 static boolean eligible(String url){
  try{URI u=new URI(url);PublicWeb.validate(u);String path=u.getRawPath();if(path==null)return true;
   String part=path.replaceFirst("/+$","");part=part.substring(part.lastIndexOf('/')+1).toLowerCase(Locale.ROOT);
   return !part.contains(".")||part.endsWith(".html")||part.endsWith(".htm")||part.endsWith(".xhtml");
  }catch(Exception e){return false;}
 }
 static boolean valid(String h,String b){return h!=null&&b!=null&&h.length()>=3&&h.length()<=120&&b.length()>=30&&b.length()<=340&&normalized(h)&&normalized(b);}
 static boolean normalized(String s){return s.equals(s.replaceAll("[\\p{Z}\\t\\n\\x0B\\f\\r\\x85]+"," ").trim());}
 static JSONObject capture(PublicWeb.Page page)throws Exception{
  if(page==null||!eligible(page.url)||page.plainDocument066!=null)return null;
  Set<String> actual=new HashSet<>(page.body),dedup=new HashSet<>();JSONArray rows=new JSONArray();
  for(String[] r:page.sectionContexts066){if(rows.length()==MAX)break;if(r.length!=2||!valid(r[0],r[1])||!actual.contains(r[1])||!dedup.add(r[0]+"\n"+r[1]))continue;rows.put(new JSONArray().put(r[0]).put(r[1]));}
  if(rows.length()==0)return null;
  JSONArray links=new JSONArray();for(String[] l:page.links)links.put(new JSONObject().put("url",l[0]).put("label",l[1]));
  return new JSONObject().put("kind","web").put("url",page.url).put("host",new URI(page.url).getHost()).put("links",links).put("excerpts",new JSONArray(page.excerpts)).put("read_at_epoch_ms",CaptureTime053.now()).put(KEY,new JSONObject().put("sections",rows));
 }
 static String answer(JSONObject a,String q){
  JSONObject cap=a==null?null:a.optJSONObject(KEY);
  if(cap==null||!"web".equals(a.optString("kind"))||!eligible(a.optString("url")))return "Najpierw przeczytaj wskazany dokument HTML.";
  String url=a.optString("url");JSONArray rows=cap.optJSONArray("sections");
  if(rows==null||rows.length()<1||rows.length()>MAX)return "Nie potwierdziłem zachowanego tekstu dokumentu.";
  Set<String> keys=q==null?Collections.emptySet():PageEvidence.localKeys(q);
  if(q!=null&&(keys.isEmpty()||keys.size()>PageEvidence.MAX_QUERY_TERMS))return "Podaj do ośmiu konkretnych haseł.";
  StringBuilder out=new StringBuilder("Dokument HTML — zachowane sekcje: "+url);int n=0;
  for(int i=0;i<rows.length()&&n<4;i++){
   JSONArray r=rows.optJSONArray(i);if(r==null||r.length()!=2||!(r.opt(0) instanceof String)||!(r.opt(1) instanceof String))continue;
   String h=r.optString(0),b=r.optString(1);if(!valid(h,b))continue;
   if(q!=null){List<PageEvidence.Scored> hits=PageEvidence.matches(Collections.singletonList(h+" "+b),keys,true);if(hits.isEmpty()||!hits.get(0).found.equals(keys)||!new ResearchNumbers066(q).permits(b))continue;}
   out.append("\n[sekcja: ").append(h).append("] „").append(b).append("”");n++;
  }
  if(n==0)return "Nie potwierdziłem pasującego fragmentu w zachowanym dokumencie HTML. To nie oznacza braku informacji w pełnej instrukcji. Źródło: "+url;
  return out.append("\nOgraniczony odczyt: do 64 widocznych krótkich akapitów z nagłówkami; pokazuję najwyżej cztery, nie jest to cała instrukcja.").append(q==null?"":"\nNie pobierałem dokumentu ponownie.").toString();
 }
}
