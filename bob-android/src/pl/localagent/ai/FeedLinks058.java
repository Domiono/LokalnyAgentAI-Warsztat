package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.json.*;
final class FeedLinks058 {
 static List<SourceLinks053.Link> links(JSONObject a){List<SourceLinks053.Link> out=new ArrayList<>();if(a==null||!"search".equals(a.optString("kind"))||!"feed".equals(a.optString("scope")))return out;JSONArray rows=a.optJSONArray("links");if(rows==null)return out;String query=a.optString("query"),origin;try{URI u=new URI(query);PublicWeb.validate(u);origin=u.getHost().replaceFirst("^www\\.","");}catch(Exception e){return out;}Set<String> seen=new HashSet<>();for(int i=0;i<Math.min(5,rows.length());i++){JSONObject row=rows.optJSONObject(i);if(row==null||!(row.opt("url") instanceof String)||!(row.opt("snippet") instanceof String)||!row.optString("snippet").contains("Tylko metadane; nie odczytałem artykułu."))continue;String url=row.optString("url");try{URI u=new URI(url);String p=PublicWeb.validate(u);if(!u.getHost().replaceFirst("^www\\.","").equals(origin)||p.contains("%")||p.toLowerCase(Locale.ROOT).matches(".*\\.(?:zip|tar|gz|exe|apk|dmg|msi|pdf|mp[34]|xml|atom|rss)$")||url.equals(query))continue;VisualWebPolicy.validate(url);if(seen.add(url))out.add(new SourceLinks053.Link(i+1,url));}catch(Exception ignored){}}return out;}
}
