import java.util.*;
import java.util.regex.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import org.jsoup.*;
import org.jsoup.nodes.*;
import org.jsoup.parser.Parser;
import org.jsoup.select.*;
class Evidence070 {
 static void require(boolean v){if(!v)throw new IllegalArgumentException("Unverified");}
 static byte[] utf(String v){return v.getBytes(StandardCharsets.UTF_8);}
 static String hex(byte[] b){StringBuilder s=new StringBuilder();for(byte x:b)s.append(String.format(Locale.ROOT,"%02x",x&255));return s.toString();}
 static String quote(String s){StringBuilder b=new StringBuilder("\"");for(int i=0;i<s.length();i++){char c=s.charAt(i);switch(c){case '"':b.append("\\\"");break;case '\\':b.append("\\\\");break;case '\b':b.append("\\b");break;case '\f':b.append("\\f");break;case '\n':b.append("\\n");break;case '\r':b.append("\\r");break;case '\t':b.append("\\t");break;default:if(c<32)b.append(String.format(Locale.ROOT,"\\u%04x",(int)c));else b.append(c);}}return b.append('"').toString();}
 static String canonical(Object v){if(v instanceof String)return quote((String)v);if(v instanceof Integer||v instanceof Long||v instanceof Boolean)return v.toString();if(v instanceof List){List<String> r=new ArrayList<>();for(Object o:(List<?>)v)r.add(canonical(o));return "["+String.join(",",r)+"]";}if(v instanceof Map){Map<?,?> m=(Map<?,?>)v;TreeMap<String,Object> sorted=new TreeMap<>();for(Object k:m.keySet()){require(k instanceof String);sorted.put((String)k,m.get(k));}List<String> r=new ArrayList<>();for(Map.Entry<String,Object> e:sorted.entrySet())r.add(quote(e.getKey())+":"+canonical(e.getValue()));return "{"+String.join(",",r)+"}";}throw new IllegalArgumentException();}
 static String sha(byte[] b)throws Exception{return hex(MessageDigest.getInstance("SHA-256").digest(b));}
 static String digest(Object v)throws Exception{return sha(utf(canonical(v)));}
 static String mac(byte[] k,Map<String,Object> body)throws Exception{require(k.length>=32);Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(k,"HmacSHA256"));m.update(utf("BobAI/public-evidence070/recovery1\0"));return hex(m.doFinal(utf(canonical(body))));}
 static Set<String> blocks=new HashSet<>(Arrays.asList("div","p","li","section","article","main","ul","ol","table","tr","td","th","dl","dt","dd","pre","blockquote","br","hr"));
 static List<String> rows(String html){
  require(utf(html).length<=2*1024*1024);Parser parser=Parser.htmlParser().setTrackErrors(100);Document doc=parser.parseInput(html,"");
  for(org.jsoup.parser.ParseError err:parser.getErrors())require(!err.getErrorMessage().toLowerCase(Locale.ROOT).contains("duplicate attribute"));
  doc.select("title,head,script,style,noscript,template,svg,iframe,nav,footer,aside,header,form,[hidden],[role=navigation],[role=banner],[role=contentinfo],[role=complementary]").remove();
  for(Element e:doc.select("[style],[aria-hidden]"))if(e.attr("aria-hidden").trim().equalsIgnoreCase("true")||Pattern.compile("display\\s*:\\s*none|visibility\\s*:\\s*hidden",Pattern.CASE_INSENSITIVE).matcher(e.attr("style")).find())e.remove();
  for(Element e:doc.select("h1,h2,h3,h4,h5,h6"))e.tagName("br").empty();
  Element root=doc.selectFirst("main,[role=main],[itemprop=articleBody]");if(root==null)root=doc.body();
  LinkedHashSet<String> rows=new LinkedHashSet<>();StringBuilder buf=new StringBuilder();boolean[] truncated={false};
  Runnable flush=()->{String v=buf.toString().trim();buf.setLength(0);int c=v.codePointCount(0,v.length());if(!truncated[0]&&c>=3&&c<=340&&rows.size()<24)rows.add(v);truncated[0]=false;};
  NodeTraversor.traverse(new NodeVisitor(){public void head(Node n,int d){if(n instanceof Element&&blocks.contains(((Element)n).normalName()))flush.run();if(n instanceof TextNode){String[] parts=((TextNode)n).getWholeText().split("\\n\\s*\\n",-1);for(int ii=0;ii<parts.length;ii++){if(ii>0)flush.run();String part=parts[ii];if(truncated[0])continue;String v=part.replaceAll("[\\s\\p{Z}]+"," ");if(v.startsWith(" ")&&(buf.length()==0||buf.charAt(buf.length()-1)==' '))v=v.substring(1);if(buf.length()+v.length()>18000){truncated[0]=true;continue;}buf.append(v);}}}public void tail(Node n,int d){if(n instanceof Element&&blocks.contains(((Element)n).normalName()))flush.run();}},root);flush.run();return new ArrayList<>(rows);}
 static Map<String,Object> source(String url,String raw)throws Exception{List<String> r=rows(raw);require(!r.isEmpty());String rawsha=sha(utf(raw));return new HashMap<>(Map.of("url",url,"raw_sha",rawsha,"rows",r,"origin_sha",digest(Map.of("url",url,"raw_sha",rawsha))));}
 static Map<String,Object> envelope(List<Map<String,Object>> sources)throws Exception{return new HashMap<>(Map.of("version",1,"scope","project-demo","topic_sha",digest("Vela"),"capture_question_sha",digest("Ile waży Vela?"),"captured_ms",1,"expires_ms",600001,"sources",sources));}
 static Map<String,Object> span(Map<String,Object> s,int si,int row,int start,int end)throws Exception{List<String> r=(List<String>)s.get("rows");require(row>=0&&row<r.size());String t=r.get(row);require(start>=0&&start<end&&end<=t.codePointCount(0,t.length()));String selected=t.substring(t.offsetByCodePoints(0,start),t.offsetByCodePoints(0,end));return Map.of("source",si,"row",row,"start",start,"end",end,"body_sha",digest(Map.of("url",s.get("url"),"row",row,"body",t)),"span_sha",digest(selected),"origin_sha",s.get("origin_sha"));}
 static boolean auth(byte[] k,Map<String,Object> e,String sig,String rid,String scope,String topic,long now,boolean accepted,boolean fresh)throws Exception{return accepted&&!fresh&&scope.equals(e.get("scope"))&&digest(topic).equals(e.get("topic_sha"))&&now>=((Number)e.get("captured_ms")).longValue()&&now<((Number)e.get("expires_ms")).longValue()&&MessageDigest.isEqual(utf(sig),utf(mac(k,e)))&&rid.equals(digest(Map.of("body",e,"mac",sig)));}
 static final Pattern MEASURE=Pattern.compile("(?<!\\S)([0-9]{1,9}(?:[.,][0-9]{1,2})?) ?(KiB|MiB|GiB|KB|MB|GB|TB|MHz|GHz|Hz|fps|FPS|ms|s|kg|km|zł|PLN|%)(?=$|[ .,!?;:])");
 static final Pattern MODIFIED=Pattern.compile("(?:[-+−±∓~≈<>≤≥]|[0-9] ?[–—]|(?<![\\p{L}\\p{N}_])(?:minus|plus)) ?$",Pattern.CASE_INSENSITIVE|Pattern.UNICODE_CASE);
 static Object[] measure(String line){Matcher m=MEASURE.matcher(line);if(!m.find())return null;String before=line.substring(0,m.start()),after=line.substring(m.end());if(MODIFIED.matcher(before.substring(Math.max(0,before.length()-12))).find()||after.trim().matches("(?s)^[/⁄∕].*")||(before+after).codePoints().anyMatch(Character::isDigit))return null;return new Object[]{Arrays.asList(before,m.group(2),after),new java.math.BigDecimal(m.group(1).replace(',','.'))};}
 static String conflict(Map<String,Object> a,Map<String,Object> b){List<String> out=new ArrayList<>();for(String x:(List<String>)a.get("rows"))for(String y:(List<String>)b.get("rows")){Object[] mx=measure(x),my=measure(y);if(mx!=null&&my!=null&&mx[0].equals(my[0])&&((java.math.BigDecimal)mx[1]).compareTo((java.math.BigDecimal)my[1])!=0)out.add(x+" | "+y);}return String.join(";",out);}
}
{
byte[] key=new byte[32];Arrays.fill(key,(byte)'k');
Map<String,Object> a=Evidence070.source("https://a.example.org/doc","<title>TRAP</title><p hidden>SECRET</p><p>Masa Vela bez baterii wynosi 5 kg w obudowie.</p><p>Zażółć 😀 nadal bez baterii.</p>");
Map<String,Object> b=Evidence070.source("https://b.example.org/doc","<p>Masa Vela bez baterii wynosi 7 kg w obudowie.</p><p>Masa Vela z baterii wynosi 9 kg w obudowie.</p>");
Map<String,Object> e=Evidence070.envelope(Arrays.asList(a,b));
String sig=Evidence070.mac(key,e),rid=Evidence070.digest(Map.of("body",e,"mac",sig));
Map<String,Object> sp=Evidence070.span(a,0,1,7,8);
Evidence070.require(sig.equals("1befa5ad457d58de92b327ce08800afa7ab68c20c7a6c73e827360064d3f7804")&&rid.equals("25227818449edc42b82b89d68e9d9db40e72a05ce823350e1de12269e6a05019")&&sp.get("span_sha").equals("7a0c50b92434b015545fe93ab723db2d4b2cdd14a441405624a9ce8be29f1d5a")&&sp.get("body_sha").equals("8c0a464982c33439d87ccadd5d55295b2c25030ae195f907c7ed9d03543f3bee")&&sp.get("origin_sha").equals("99390d9b1fc3856a1f5797a1ff7ba50d77ae7b8775942b27fdc5169794497b79"));
Evidence070.require(Evidence070.auth(key,e,sig,rid,"project-demo","Vela",2,true,false)&&!Evidence070.auth(key,e,sig,rid,"other","Vela",2,true,false)&&!Evidence070.auth(key,e,sig,rid,"project-demo","Vela",600001,true,false)&&!Evidence070.auth(key,e,sig,rid,"project-demo","Vela",2,true,true));
Evidence070.require(a.get("rows").equals(List.of("Masa Vela bez baterii wynosi 5 kg w obudowie.","Zażółć 😀 nadal bez baterii.")));
Evidence070.require(Evidence070.conflict(a,b).equals("Masa Vela bez baterii wynosi 5 kg w obudowie. | Masa Vela bez baterii wynosi 7 kg w obudowie."));
boolean rejected=false;try{Evidence070.rows("<p hidden hidden=\"false\">TRAP</p>");}catch(IllegalArgumentException ex){rejected=true;}Evidence070.require(rejected);
Map<String,Object> c=Evidence070.source("https://c.example.org/doc","<p>Ciśnienie układu Sfera na biegu wynosi 5 kg w obudowie.</p><p>Ciśnienie układu Sfera na postoju wynosi 9 kg w obudowie.</p><p>Waga urządzenia wynosi − 7 kg w obudowie.</p><p>Wersja 2 ma masę 5 kg w obudowie.</p>");
Map<String,Object> d=Evidence070.source("https://d.example.org/doc","<p>Ciśnienie układu Sfera na biegu wynosi 5,00 kg w obudowie.</p><p>Ciśnienie układu Sfera na postoju wynosi 6 kg w obudowie.</p><p>Waga urządzenia wynosi − 5 kg w obudowie.</p><p>Wersja 2 ma masę 7 kg w obudowie.</p>");
Evidence070.require(Evidence070.conflict(c,d).equals("Ciśnienie układu Sfera na postoju wynosi 9 kg w obudowie. | Ciśnienie układu Sfera na postoju wynosi 6 kg w obudowie."));
byte[] wrong=new byte[32];Evidence070.require(!Evidence070.auth(wrong,e,sig,rid,"project-demo","Vela",2,true,false));a.put("rows",List.of("tampered"));Evidence070.require(!Evidence070.auth(key,e,sig,rid,"project-demo","Vela",2,true,false));
System.out.println("ALL SIX JAVA PARITY CHECKS VERIFIED");System.exit(0);
}
/exit
