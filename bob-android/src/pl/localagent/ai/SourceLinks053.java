package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.json.*;
/** Do not renumber or expose research link unless its saved read matches. */
final class SourceLinks053 {
 static final class Link{final int number;final String url;Link(int n,String u){number=n;url=u;}}
 static List<Link> verified(JSONObject a){
  List<Link> result=new ArrayList<>();if(a==null||!Arrays.asList("grounded","history_search","research").contains(a.optString("kind")))return result;
  JSONArray links=a.optJSONArray("sources"),rows=a.optJSONArray("read_sources");if(links==null)return result;boolean research="research".equals(a.optString("kind"));
  for(int i=0;i<Math.min(research?(a.optBoolean("research_bundle",false)?9:3):4,links.length());i++){
   Object raw=links.opt(i);if(!(raw instanceof String))continue;String url=(String)raw;try{PublicWeb.validate(new URI(url));}catch(Exception e){continue;}
   if(research){if(rows==null)continue;JSONObject row=rows.optJSONObject(i);if(row==null||!"web".equals(row.optString("kind"))||!url.equals(row.optString("url")))continue;
    JSONArray excerpts=row.optJSONArray("excerpts");boolean has=false;if(excerpts!=null)for(int j=0;j<Math.min(128,excerpts.length());j++)if(excerpts.opt(j) instanceof String&&!excerpts.optString(j).trim().isEmpty()){has=true;break;}if(!has)continue;}
   result.add(new Link(i+1,url));
  }
  return result;
 }
}
