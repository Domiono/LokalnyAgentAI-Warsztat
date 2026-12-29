package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.*;
import org.json.*;
/** Fresh capture only of selected verified source, compare bounded literal excerpts. */
final class ResearchRefresh054{
 static Integer request(String text){Matcher m=Pattern.compile("(?:odswiez|odczytaj ponownie|sprawdz ponownie) zrodlo\\s+s?(\\d{1,2})[.!?]*").matcher(ResearchPolicy.fold(text));return m.matches()?Integer.parseInt(m.group(1)):null;}
 static JSONObject target(JSONObject a,int index){
  if(a==null||!"research".equals(a.optString("kind")))return null;
  for(SourceLinks053.Link l:SourceLinks053.verified(a))if(l.number==index)return a.optJSONArray("read_sources").optJSONObject(index-1);
  return null;
 }
 static List<String> strings(JSONArray rows){List<String> data=new ArrayList<>();if(rows!=null)for(int i=0;i<Math.min(128,rows.length());i++)if(rows.opt(i) instanceof String)data.add(rows.optString(i));return PageEvidence.snapshot(data);}
 static String compare(JSONObject old,JSONObject fresh)throws Exception{
  if(!old.getString("url").equals(fresh.getString("url")))throw new IllegalArgumentException();
  List<String> before=strings(old.optJSONArray("excerpts")),after=strings(fresh.optJSONArray("excerpts"));if(before.isEmpty()||after.isEmpty())throw new IllegalArgumentException();
  int common=0;for(String x:before)if(after.contains(x))common++;
  String url=fresh.getString("url");
  return "Ponowny odczyt tego samego publicznego źródła: "+url+".\nPoprzedni: "+CaptureTime053.label(old)+"\nNowy: "+CaptureTime053.label(fresh)+"\nW nowym ograniczonym odczycie zachowało się "+common+"/"+before.size()+" poprzednich fragmentów; "+(before.size()-common)+" nie odnaleziono. To nie dowód zmiany całej strony.\n"+PageEvidence.result(url,after,"");
 }
 static final class Result{final String text;final JSONObject evidence;Result(String t,JSONObject e){text=t;evidence=e;}}
 static Result run(JSONObject a,int index){
  JSONObject old=target(a,index);
  if(old==null)return new Result("Nie ma takiego potwierdzonego źródła do odświeżenia.",a);
  try{
   PublicWeb.Page page=PublicWeb.readPage(old.getString("url"));PublicWeb.validate(new URI(page.url));
   JSONArray links=new JSONArray();for(String[] l:page.links)links.put(new JSONObject().put("url",l[0]).put("label",l[1]));
   JSONObject fresh=new JSONObject().put("kind","web").put("host",new URI(page.url).getHost()).put("url",page.url).put("links",links).put("excerpts",new JSONArray(page.excerpts)).put("read_at_epoch_ms",CaptureTime053.now());
   return new Result(compare(old,fresh),fresh);
  }catch(PublicWeb.RateLimit e){return new Result("Limit ponownego odczytu. Zachowuję poprzednie źródło, nie ponawiam automatycznie.",a);}
  catch(Exception e){return new Result("Nie potwierdziłem ponownego odczytu tego źródła. Zachowuję poprzednie fragmenty.",a);}
 }
}
