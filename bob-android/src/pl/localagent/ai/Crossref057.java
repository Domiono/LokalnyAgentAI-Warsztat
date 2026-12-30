package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
final class Crossref057{
 static final String HOST="api.crossref.org";static final int CAP=256*1024;
 static final LinkedHashMap<String,GithubIssues056.Entry> cache=new LinkedHashMap<>();
 static String request(String text){Matcher m=Pattern.compile("(?iu)(?:znajdź|znajdz|wyszukaj|poszukaj|szukaj)\\s+(?:mi\\s+)?(?:publikacje|artykuły|artykuly)\\s+naukowe\\s+(?:o\\s+|na\\s+temat\\s+)?(.{2,300})").matcher(text.trim());return m.matches()?m.group(1).trim():null;}
 static String clean(String s,int max){s=StackOverflowSearch056.clean(s);return s.substring(0,Math.min(max,s.length()));}
 static JSONObject parse(byte[] raw,String q)throws Exception{
  if(raw.length>CAP)throw new IOException("limit");JSONObject d=new JSONObject(new String(raw,StandardCharsets.UTF_8)),m=d.optJSONObject("message");JSONArray items=m==null?null:m.optJSONArray("items"),links=new JSONArray();Set<String> seen=new HashSet<>();
  if(!"ok".equals(d.opt("status"))||items==null)throw new IOException("format");
  for(int i=0;i<Math.min(5,items.length());i++){JSONObject r=items.optJSONObject(i);if(r==null)continue;Object rawDoi=r.opt("DOI");JSONArray title=r.optJSONArray("title");if(!(rawDoi instanceof String)||title==null||!(title.opt(0) instanceof String))continue;String doi=(String)rawDoi;if(!doi.matches("10\\.\\d{4,9}/[A-Za-z0-9._/-]{1,180}"))continue;String url="https://doi.org/"+doi;
   try{PublicWeb.validate(new URI(url));}catch(Exception e){continue;}
   String label=clean(title.getString(0),160);if(label.isEmpty()||!seen.add(doi.toLowerCase(Locale.ROOT)))continue;
   JSONObject pub=r.optJSONObject("published");JSONArray dp=pub==null?null:pub.optJSONArray("date-parts"),first=dp==null?null:dp.optJSONArray(0);Object y=first==null?null:first.opt(0);int year=y instanceof Integer?(Integer)y:0;
   JSONArray source=r.optJSONArray("container-title");String journal=source!=null&&source.opt(0) instanceof String?clean(source.getString(0),100):"";
   String desc=(year>=1000&&year<=2100?"Rok "+year+". ":"")+(journal.isEmpty()?"":"Źródło: "+journal+". ")+"Metadane publikacji, nie zweryfikowane ustalenia.";
   links.put(new JSONObject().put("url",url).put("label",label).put("snippet",desc));
  }
  if(links.length()==0)throw new IOException("no results");
  return new JSONObject().put("query",q).put("links",links).put("provider","Crossref — publiczne metadane publikacji (bez pełnej treści)").put("scope","crossref");
 }
 static synchronized JSONObject search(String query)throws Exception{
  String q=PublicSearchPolicy.check(query),k=q.toLowerCase(Locale.ROOT);long now=android.os.SystemClock.elapsedRealtime();GithubIssues056.Entry old=cache.get(k);
  if(old!=null&&now-old.at<60000){JSONObject result=new JSONObject(old.result);result.put("provider",result.getString("provider")+" (zapisany odczyt, bez ponownego łączenia)");return result;}
  PublicWeb.checkCooldown(HOST);HttpsURLConnection c=(HttpsURLConnection)new URL("https://"+HOST+"/works?rows=5&select=DOI,title,published,container-title&query.bibliographic="+URLEncoder.encode(q,"UTF-8")).openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/json");c.setRequestProperty("Accept-Encoding","identity");c.setRequestProperty("User-Agent","BobAI/0.57 public bibliographic search");
  try{int code=c.getResponseCode();if(code==429)PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));String type=c.getContentType(),enc=c.getHeaderField("Content-Encoding");
   if(code!=200||type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json")||enc!=null&&!enc.equalsIgnoreCase("identity"))throw new IOException("response");
   JSONObject result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP),q);}
   if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(k,new GithubIssues056.Entry(android.os.SystemClock.elapsedRealtime(),result.toString()));return result;
  }finally{c.disconnect();}
 }
}
