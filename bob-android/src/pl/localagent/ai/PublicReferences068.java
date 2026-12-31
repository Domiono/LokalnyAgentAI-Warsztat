package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import java.util.regex.Pattern;
import org.jsoup.nodes.Element;
import org.json.*;
/** Only visible referenced links paired with an actual short body paragraph. */
final class PublicReferences068{
 static final String KEY="external_refs068";
 static final Pattern CUE=Pattern.compile("\\b(?:zrodlo|zrodla|bibliografia|publikacj\\w*|badani\\w*|raport\\w*|reference\\w*|source\\w*|citation\\w*|study|report)\\b");
 static String clean(String s){return s.replaceAll("[\\p{Z}\\t\\n\\x0B\\f\\r\\x85]+"," ").trim();}
 static boolean eligible(String url,String origin){
  try{URI u=new URI(url);PublicWeb.validate(u);String host=PublicResearch.host(url);if(host.equals(origin))return false;
   String path=u.getPath();if(path==null)return true;String part=path.replaceFirst("/+$","");part=part.substring(part.lastIndexOf('/')+1).toLowerCase(Locale.ROOT);
   return !part.contains(".")||part.endsWith(".html")||part.endsWith(".htm")||part.endsWith(".xhtml");
  }catch(Exception e){return false;}
 }
 static List<String[]> raw(Element root,List<String> body,Runnable checkpoint){
  Set<String> actual=new HashSet<>(body);List<String[]> out=new ArrayList<>();int visited=0;
  for(Element a:root.select("a[href]")){
   if((visited++&127)==0)checkpoint.run();if(out.size()>=24)break;
   String href=a.attr("href"),label=clean(a.text());
   if(!(href.startsWith("https://")||href.startsWith("//"))||label.length()<3||label.length()>100||href.length()>800)continue;
   Element parent=a.parent();boolean cite=false;
   while(parent!=null&&parent!=root&&!Arrays.asList("p","li","dd").contains(parent.normalName())){cite|="cite".equals(parent.normalName());parent=parent.parent();}
   if(parent==null||parent==root)continue;
   String context=clean(parent.text());if(context.length()<30||context.length()>340||!actual.contains(context)||!context.contains(label)||(!cite&&!CUE.matcher(ResearchPolicy.fold(context)).find()))continue;
   out.add(new String[]{href,label,context});
  }return out;
 }
 static JSONArray capture(List<String[]> raw,String base)throws Exception{
  String host=PublicResearch.host(base);Set<String> seen=new HashSet<>();JSONArray result=new JSONArray();
  for(String[] r:raw){
   if(r.length!=3)continue;
   String u=r[0].startsWith("//")?"https:"+r[0]:r[0];if(!eligible(u,host))continue;
   String key=PublicResearch.resourceKey(u);if(key==null||!seen.add(key))continue;
   result.put(new JSONObject().put("url",u).put("label",r[1]).put("context",r[2]));if(result.length()>=8)break;
  }return result;
 }
}
