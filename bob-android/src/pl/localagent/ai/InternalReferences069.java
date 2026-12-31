package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.jsoup.nodes.Element;
import org.json.*;
/** Actual visible same-origin body links, independent of numbered navigation. */
final class InternalReferences069 {
 static final String KEY="internal_refs069";
 static boolean eligible(String url,String base){
  try{URI u=new URI(url);PublicWeb.validate(u);String key=PublicResearch.resourceKey(url);
   if(key==null||key.equals(PublicResearch.resourceKey(base))||!PublicResearch.host(url).equals(PublicResearch.host(base)))return false;
   String part=u.getPath().replaceFirst("/+$","");part=part.substring(part.lastIndexOf('/')+1).toLowerCase(Locale.ROOT);
   return !part.contains(".")||part.endsWith(".html")||part.endsWith(".htm")||part.endsWith(".xhtml");
  }catch(Exception e){return false;}
 }
 static List<String[]> raw(Element root,List<String> body,Runnable checkpoint){
  Set<String> actual=new HashSet<>(body);List<String[]> out=new ArrayList<>();int visited=0;
  for(Element a:root.select("a[href]")){
   if((visited++&127)==0)checkpoint.run();if(out.size()>=24)break;
   String href=a.attr("href"),label=PublicReferences068.clean(a.text());
   if(href.isEmpty()||href.startsWith("#")||href.length()>800||label.length()<3||label.length()>100)continue;
   Element parent=a.parent();
   while(parent!=null&&parent!=root&&!Arrays.asList("p","li","dd").contains(parent.normalName()))parent=parent.parent();
   if(parent==null||parent==root)continue;
   String context=PublicReferences068.clean(parent.text());
   if(context.length()<30||context.length()>340||!actual.contains(context)||!context.contains(label))continue;
   out.add(new String[]{href,label,context});
  }return out;
 }
 static JSONArray capture(List<String[]> raw,String base)throws Exception{
  JSONArray result=new JSONArray();Set<String> seen=new HashSet<>();URI origin=new URI(base);
  for(String[] r:raw){
   if(r.length!=3)continue;
   try{String u=origin.resolve(r[0]).toString();if(!eligible(u,base))continue;String key=PublicResearch.resourceKey(u);if(!seen.add(key))continue;
    result.put(new JSONObject().put("url",u).put("label",r[1]).put("context",r[2]));if(result.length()>=8)break;
   }catch(Exception ignored){}
  }return result;
 }
}
