package pl.localagent.ai;
import java.io.*;
import java.net.*;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.zip.GZIPInputStream;
import javax.net.ssl.HttpsURLConnection;
import org.json.*;
import org.jsoup.parser.Parser;
final class StackOverflowSearch056{
 static final String HOST="api.stackexchange.com";static final int CAP=512*1024;static long backoff=0;
 static final LinkedHashMap<String,Entry> cache=new LinkedHashMap<>();
 static final class Entry{final long at;final String result;Entry(long t,String s){at=t;result=s;}}
 static String clean(String s){s=Parser.unescapeEntities(s,false).replaceAll("[\\p{Cntrl}\\p{Cf}]"," ").replaceAll("\\s+"," ").trim();return s.substring(0,Math.min(160,s.length()));}
 static JSONObject parse(byte[] raw,String encoding,String q)throws Exception{
  if(raw.length>CAP)throw new IOException("Odpowiedź przekracza limit.");
  if("gzip".equalsIgnoreCase(encoding)||raw.length>=2&&(raw[0]&255)==31&&(raw[1]&255)==139){
   try(InputStream in=new GZIPInputStream(new ByteArrayInputStream(raw))){raw=ArtifactPhoto.readBounded(in,CAP);}
  }else if(encoding!=null&&!encoding.isEmpty()&&!encoding.equalsIgnoreCase("identity"))throw new IOException("Nieobsługiwane kodowanie.");
  JSONObject d=new JSONObject(new String(raw,StandardCharsets.UTF_8));long now=android.os.SystemClock.elapsedRealtime();
  Object b=d.opt("backoff");if(b instanceof Number){long sec=((Number)b).longValue();if(sec>0)backoff=Math.max(backoff,sec>(Long.MAX_VALUE-now)/1000?Long.MAX_VALUE:now+sec*1000);}
  if(d.has("quota_remaining")&&d.optInt("quota_remaining",-1)==0)backoff=Math.max(backoff,now+3600000);
  JSONArray items=d.optJSONArray("items"),links=new JSONArray();Set<Long> seen=new HashSet<>();
  if(d.has("error_id")||items==null)throw new IOException("Publiczne API nie zwróciło listy pytań.");
  for(int i=0;i<Math.min(5,items.length());i++){
   JSONObject row=items.optJSONObject(i);if(row==null)continue;Object rawId=row.opt("question_id");if(!(rawId instanceof Integer||rawId instanceof Long))continue;long id=((Number)rawId).longValue();
   Object u=row.opt("link"),t=row.opt("title");if(id<=0||!(u instanceof String)||!(t instanceof String))continue;
   String link=(String)u,label=clean((String)t);
   try{URI uri=new URI(link);PublicWeb.validate(uri);if(!"stackoverflow.com".equals(uri.getHost())||!uri.getRawPath().matches("/questions/"+id+"(?:/[A-Za-z0-9_~%-]+)?/?"))continue;}catch(Exception e){continue;}
   if(label.isEmpty()||!seen.add(id))continue;
   Object acceptedId=row.opt("accepted_answer_id");boolean accepted=(acceptedId instanceof Integer||acceptedId instanceof Long)&&((Number)acceptedId).longValue()>0;
   links.put(new JSONObject().put("url",link).put("label",label).put("snippet",accepted?"Pytanie ma zaakceptowaną odpowiedź. Nie odczytałem jeszcze jej treści.":"Wynik wyszukiwania pytania; treść odpowiedzi niepotwierdzona."));
  }
  if(links.length()==0)throw new IOException("Nie uzyskałem potwierdzonych publicznych pytań.");
  return new JSONObject().put("query",q).put("links",links).put("provider","Stack Overflow — oficjalne API publicznych pytań, nie zweryfikowane odpowiedzi").put("scope","stack");
 }
 static synchronized JSONObject search(String query)throws Exception{
  String q=PublicSearchPolicy.check(query),k=q.toLowerCase(Locale.ROOT);long now=android.os.SystemClock.elapsedRealtime();Entry old=cache.get(k);
  if(old!=null&&now-old.at<60000){JSONObject r=new JSONObject(old.result);r.put("provider",r.getString("provider")+" (zapisany odczyt, bez ponownego łączenia)");return r;}
  if(backoff>now)throw new IOException("API wymaga przerwy; nie ponawiam odczytu.");
  PublicWeb.checkCooldown(HOST);
  URL url=new URL("https://"+HOST+"/2.3/search/advanced?site=stackoverflow&pagesize=5&sort=relevance&order=desc&answers=1&q="+URLEncoder.encode(q,"UTF-8"));
  HttpsURLConnection c=(HttpsURLConnection)url.openConnection(Proxy.NO_PROXY);c.setInstanceFollowRedirects(false);c.setUseCaches(false);c.setConnectTimeout(18000);c.setReadTimeout(18000);c.setRequestMethod("GET");c.setRequestProperty("Accept","application/json");c.setRequestProperty("Accept-Encoding","gzip");c.setRequestProperty("User-Agent","BobAI/0.56 public question search");
  try{
   int code=c.getResponseCode();if(code==429)PublicWeb.rateLimit(HOST,c.getHeaderField("Retry-After"));if(code!=200)throw new IOException("Publiczne API zwróciło HTTP "+code+".");
   String type=c.getContentType();if(type==null||!type.toLowerCase(Locale.ROOT).startsWith("application/json"))throw new IOException("Nieobsługiwana odpowiedź API.");
   JSONObject result;try(InputStream in=c.getInputStream()){result=parse(ArtifactPhoto.readBounded(in,CAP),c.getHeaderField("Content-Encoding"),q);}
   if(cache.size()>=8)cache.remove(cache.keySet().iterator().next());cache.put(k,new Entry(android.os.SystemClock.elapsedRealtime(),result.toString()));return result;
  }finally{c.disconnect();}
 }
}
