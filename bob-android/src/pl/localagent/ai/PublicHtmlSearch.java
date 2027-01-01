package pl.localagent.ai;
import java.io.IOException;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.*;
import java.util.regex.*;
import org.jsoup.nodes.*;
import org.jsoup.parser.Parser;
/** Read ordinary public search-result HTML only. One explicit query; no challenge bypass. */
final class PublicHtmlSearch {
 private static final String HOST="html.duckduckgo.com";
 private static final Set<String> HIDDEN_TAG=new HashSet<>(Arrays.asList("head","script","style","noscript","template","svg","iframe"));
 private static final Set<String> AD=new HashSet<>(Arrays.asList("result--ad","result__a--ad","result--sponsored","result__a--sponsored","result__snippet--ad","result__snippet--sponsored"));
 private static boolean host(String h){return HOST.equalsIgnoreCase(h)||"duckduckgo.com".equalsIgnoreCase(h);}
 // HTML inert is boolean by presence; rel is an ASCII whitespace token list.
 private static boolean sponsored(Element e){return e.normalName().equals("a")&&Arrays.asList(e.attr("rel").toLowerCase(Locale.ROOT).split("[ \t\n\f\r]+")).contains("sponsored");}
 private static boolean hiddenSelf(Element e){return HIDDEN_TAG.contains(e.normalName())||e.hasAttr("inert")||sponsored(e)||VisibleEvidence.hiddenSelf(e)||!Collections.disjoint(AD,e.classNames());}
 private static boolean visible(Element e){int depth=0;for(Element p=e;p!=null;p=p.parent()){if(++depth>256||hiddenSelf(p))return false;}return true;}
 private static void collect(Node n,List<String> parts,int[] size,int depth)throws IOException{
  if(depth>256||size[0]>=180)return;if(n instanceof Element&&hiddenSelf((Element)n))return;
  if(n instanceof TextNode){String t=((TextNode)n).getWholeText();parts.add(t);size[0]+=t.codePointCount(0,t.length());return;}
  for(Node child:n.childNodes())collect(child,parts,size,depth+1);
 }
 private static String text(Element e,int cap)throws IOException{List<String> parts=new ArrayList<>();collect(e,parts,new int[]{0},0);String t=String.join(" ",parts).replaceAll("[\\p{Cc}\\p{Cf}]"," ").replaceAll("[\\s\\p{Z}]+"," ").trim();int n=t.codePointCount(0,t.length());return n<=cap?t:t.substring(0,t.offsetByCodePoints(0,cap));}
 private static final Set<String> TRACKING_ONLY=new HashSet<>(Arrays.asList("utm_source","utm_medium","utm_campaign","utm_term","utm_content","utm_id","gclid","fbclid","msclkid"));
 static String cleanResultTarget066(String address)throws Exception{
  if(address==null||address.matches("(?s).*[^\\x21-\\x7e].*"))throw new IOException("Nieobsługiwany adres wyniku.");
  URI u=new URI(address);
  if(address.contains("?")){
   String query=u.getRawQuery();if(query==null)throw new IOException("Nieobsługiwany adres wyniku.");String[] fields=query.split("&",-1);if(fields.length<1||fields.length>12)throw new IOException("Nieobsługiwany adres wyniku.");Set<String> seen=new HashSet<>();
   for(String field:fields){int cut=field.indexOf('=');if(cut<1)throw new IOException("Nieobsługiwany adres wyniku.");String key=field.substring(0,cut),value=field.substring(cut+1);if(!TRACKING_ONLY.contains(key)||!seen.add(key)||!value.matches("(?:[A-Za-z0-9._~+\\-]|%[0-9A-Fa-f]{2}){0,180}"))throw new IOException("Nieobsługiwany adres wyniku.");}
  }
  if(address.contains("#")&&(u.getRawFragment()==null||!u.getRawFragment().matches("[A-Za-z0-9_.-]{1,100}")))throw new IOException("Nieobsługiwany adres wyniku.");
  String base=u.getScheme()+"://"+u.getRawAuthority()+(u.getRawPath()==null?"":u.getRawPath());PublicWeb.validate(new URI(base));return base;
 }
 private static String resultUrl(String href)throws Exception{
  if(href==null||href.length()>3000||href.matches("(?s).*[^\\x21-\\x7e].*"))return null;
  URI target=new URI(href.startsWith("//")?"https:"+href:href);
  if(!target.isAbsolute())target=new URI("https://"+HOST+"/").resolve(target);
  if(host(target.getHost())&&"/l/".equals(target.getPath())){
   String q=target.getRawQuery();if(q==null)return null;String decoded=null;
   for(String part:q.split("&")){int cut=part.indexOf('=');if(cut>0&&part.substring(0,cut).equals("uddg")){if(decoded!=null)return null;decoded=URLDecoder.decode(part.substring(cut+1),"UTF-8");}}
   if(decoded==null)return null;target=new URI(decoded);
  }
  if(host(target.getHost()))return null;return cleanResultTarget066(target.toString());
 }
 static List<String[]> parse(String raw)throws IOException{
  if(raw==null||raw.length()>1024*1024)throw new IOException("Nieprawidłowa lub za duża odpowiedź wyszukiwarki.");
  String lower=raw.toLowerCase(Locale.ROOT);
  if(raw.chars().filter(c->c=='<').limit(50_001).count()>50_000)throw new IOException("Zbyt złożona odpowiedź wyszukiwarki.");
  if(lower.contains("anomaly-modal")||lower.contains("challenge-form")||lower.contains("g-recaptcha")||lower.contains("h-captcha"))throw new IOException("Wyszukiwarka wymaga dodatkowego sprawdzenia. Nie omijam go.");
  // Existing Jsoup document parser/static visibility policy; bounded by raw
  // 1MiB response and 500 inspected anchors. Preserve provider order.
  Parser parser=Parser.htmlParser().setTrackErrors(100);Document doc=parser.parseInput(raw,"");
  // Duplicate attributes may choose different visibility/URL in different
  // parsers. Hold the entire provider result instead of choosing one.
  if(parser.getErrors().size()>=100||parser.getErrors().stream().anyMatch(e->e.getErrorMessage().contains("Dropped duplicate attribute(s)")))throw new IOException("Nie potwierdziłem jednoznacznego formatu wyników wyszukiwania.");
  LinkedHashMap<String,String[]> rows=new LinkedHashMap<>();Map<String,String> snippets=new HashMap<>();int seen=0;
  for(Element a:doc.select("a")){if(++seen>500)break;ResearchStop059.check();if(!visible(a))continue;Set<String> classes=a.classNames();if(!classes.contains("result__a")&&!classes.contains("result__snippet"))continue;
   try{String url=resultUrl(a.attr("href")),key=url==null?null:PublicResearch.resourceKey(url);if(key==null)continue;String caption=text(a,classes.contains("result__a")?160:180);if(caption.isEmpty())continue;
    if(classes.contains("result__a")&&rows.size()<5)rows.putIfAbsent(key,new String[]{url,caption,""});
    else if(classes.contains("result__snippet")&&snippets.size()<20)snippets.putIfAbsent(key,caption);
   }catch(Exception ignored){}
  }
  if(rows.isEmpty())throw new IOException("Nie znaleziono publicznych wyników w dostępnym formacie.");
  for(Map.Entry<String,String[]> row:rows.entrySet())row.getValue()[2]=snippets.getOrDefault(row.getKey(),"");
  return new ArrayList<>(rows.values());
 }
 static List<String[]> query(String text)throws Exception{
  return parse(PublicSearchTransport071.fetch("general",text));
 }
}
