package pl.localagent.ai;
import java.io.IOException;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
/** Read ordinary public search-result HTML only. One explicit query; no challenge bypass. */
final class PublicHtmlSearch {
 private static final String HOST="html.duckduckgo.com";
 private static final Pattern ANCHOR=Pattern.compile("(?is)<a\\b([^>]{0,8000})>(.*?)</a\\s*>");
 private static final Pattern ATTR=Pattern.compile("(?is)([a-z][a-z0-9_:-]*)\\s*=\\s*([\"'])(.*?)\\2");
 private static boolean host(String h){return HOST.equalsIgnoreCase(h)||"duckduckgo.com".equalsIgnoreCase(h);}
 private static String htmlEntities(String raw){
  String t=raw.replace("&amp;","&").replace("&nbsp;"," ").replace("&quot;","\"").replace("&#39;","'").replace("&lt;","<").replace("&gt;",">");
  Matcher m=Pattern.compile("&#(x[0-9a-fA-F]{1,6}|[0-9]{1,7});").matcher(t);StringBuffer out=new StringBuffer();
  while(m.find()){String s=m.group(1);int c;try{c=s.startsWith("x")?Integer.parseInt(s.substring(1),16):Integer.parseInt(s);}catch(Exception e){c=32;}
   String replacement=Character.isValidCodePoint(c)&&!Character.isISOControl(c)&&!(c>=0xd800&&c<=0xdfff)?new String(Character.toChars(c)):" ";m.appendReplacement(out,Matcher.quoteReplacement(replacement));}
  m.appendTail(out);return out.toString();
 }
 private static String text(String s,int cap){String t=htmlEntities(s.replaceAll("(?s)<[^>]{0,2000}>"," ")).replaceAll("[\\p{Cntrl}\\p{Cf}]"," ").replaceAll("\\s+"," ").trim();return t.substring(0,Math.min(cap,t.length()));}
 private static Map<String,String> attrs(String s){Map<String,String> result=new LinkedHashMap<>();Matcher m=ATTR.matcher(s);while(m.find())result.putIfAbsent(m.group(1).toLowerCase(Locale.ROOT),htmlEntities(m.group(3)));return result;}
 private static String resultUrl(String href)throws Exception{
  if(href==null||href.length()>3000)return null;
  URI target=new URI(href.startsWith("//")?"https:"+href:href);
  if(!target.isAbsolute())target=new URI("https://"+HOST+"/").resolve(target);
  if(host(target.getHost())&&"/l/".equals(target.getPath())){
   String q=target.getRawQuery();if(q==null)return null;String decoded=null;
   for(String part:q.split("&")){int cut=part.indexOf('=');if(cut>0&&part.substring(0,cut).equals("uddg")){if(decoded!=null)return null;decoded=URLDecoder.decode(part.substring(cut+1),"UTF-8");}}
   if(decoded==null)return null;target=new URI(decoded);
  }
  if(host(target.getHost()))return null;PublicWeb.validate(target);return target.toString();
 }
 static List<String[]> parse(String raw)throws IOException{
  if(raw==null||raw.length()>1024*1024)throw new IOException("Nieprawidłowa lub za duża odpowiedź wyszukiwarki.");
  String lower=raw.toLowerCase(Locale.ROOT);
  if(lower.contains("anomaly-modal")||lower.contains("challenge-form")||lower.contains("g-recaptcha")||lower.contains("h-captcha"))throw new IOException("Wyszukiwarka wymaga dodatkowego sprawdzenia. Nie omijam go.");
  String h=raw.replaceAll("(?is)<!--.*?-->|<(script|style|noscript|template|iframe)\\b[^>]*>.*?</\\1\\s*>"," ");
  LinkedHashMap<String,String[]> rows=new LinkedHashMap<>();Map<String,String> snippets=new HashMap<>();
  Matcher m=ANCHOR.matcher(h);int seen=0;
  while(m.find()&&seen++<500){
   Map<String,String> a=attrs(m.group(1));List<String> classes=Arrays.asList(a.getOrDefault("class","").split("\\s+"));
   if(!classes.contains("result__a")&&!classes.contains("result__snippet"))continue;
   if(classes.contains("result__a--ad")||classes.contains("result__a--sponsored"))continue;
   try{String url=resultUrl(a.get("href"));if(url==null)continue;String caption=text(m.group(2),classes.contains("result__a")?160:180);if(caption.isEmpty())continue;
    if(classes.contains("result__a")&&rows.size()<5)rows.putIfAbsent(url,new String[]{url,caption,""});
    else if(classes.contains("result__snippet")&&snippets.size()<20)snippets.putIfAbsent(url,caption);
   }catch(Exception ignored){}
  }
  if(rows.isEmpty())throw new IOException("Nie znaleziono publicznych wyników w dostępnym formacie.");
  for(String[] row:rows.values())row[2]=snippets.getOrDefault(row[0],"");
  return new ArrayList<>(rows.values());
 }
 static List<String[]> query(String text)throws Exception{
  String q=PublicSearchPolicy.check(text);VisualWebFetch.Result r=VisualWebFetch.get(VisualWebPolicy.search(q),new VisualWebPolicy.Budget(),true,HOST);
  if(!r.mime.equals("text/html")&&!r.mime.equals("application/xhtml+xml"))throw new IOException("Wyszukiwarka nie zwróciła HTML.");
  if(r.bytes.length>1024*1024)throw new IOException("Za duża odpowiedź wyszukiwarki.");
  return parse(new String(r.bytes,StandardCharsets.UTF_8));
 }
}
