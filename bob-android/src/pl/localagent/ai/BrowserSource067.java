package pl.localagent.ai;
import java.net.URI;
import java.util.*;
import org.json.*;
/** Same already-read numbered source in Bob's own WWW panel, no GET. */
final class BrowserSource067{
 static BrowserPanel.Entry snapshot(JSONObject a,int number,String url){
  try{
   if(a==null||!"research".equals(a.optString("kind")))return null;
   boolean confirmed=false;for(SourceLinks053.Link l:SourceLinks053.verified(a))if(l.number==number&&l.url.equals(url))confirmed=true;if(!confirmed)return null;
   JSONObject row=a.getJSONArray("read_sources").getJSONObject(number-1);List<String> parts=ResearchAudit059.passages(row);if(parts.isEmpty())return null;
   URI origin=new URI(url);String host=origin.getHost();PublicWeb.validate(origin);
   JSONArray stored=row.optJSONArray("links"),list=new JSONArray();List<String[]> links=new ArrayList<>();
   if(stored!=null)for(int i=0;i<Math.min(8,stored.length());i++){
    JSONObject item=stored.optJSONObject(i);if(item==null)continue;String u=item.optString("url"),label=item.optString("label").replaceAll("[\\p{Cntrl}\\s]+"," ").trim();
    try{URI target=new URI(u);PublicWeb.validate(target);if(!PublicResearch.host(u).equals(PublicResearch.host(url))||label.isEmpty())continue;label=label.substring(0,Math.min(160,label.length()));links.add(new String[]{u,label});list.put(new JSONObject().put("url",u).put("label",label));}catch(Exception invalid){}
   }
   JSONObject evidence=new JSONObject().put("kind","web").put("url",url).put("host",host).put("links",list).put("excerpts",new JSONArray(parts));
   for(String k:new String[]{"read_at_epoch_ms","source_dates065","source_identity065"})if(row.has(k))evidence.put(k,row.get(k));
   StringBuilder text=new StringBuilder("Zachowany odczyt źródła S"+number+": "+url+"\n"+CaptureTime053.label(row)+"\nFragmenty treści, nie pełna strona. Bez ponownego połączenia.");
   for(String v:parts)text.append("\n• „").append(v).append("”");
   return new BrowserPanel.Entry(url,text.toString(),evidence,links);
  }catch(Exception e){return null;}
 }
}
