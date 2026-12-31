package pl.localagent.ai;

import java.util.*;
import java.util.regex.*;
import java.util.function.*;
import java.io.*;
import java.nio.charset.StandardCharsets;
import java.security.*;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import org.json.*;
import org.jsoup.nodes.*;
import org.jsoup.parser.Parser;
import org.jsoup.select.*;
final class PublicCaptureBridge070 {
 static final long TTL=600000L;
 static final int CAP=2*1024*1024;
 static final boolean DEFAULT_ENABLED=false;
 static void require(boolean v){if(!v)throw new IllegalArgumentException("Unverified public capture");}
 static byte[] utf(String v){return v.getBytes(StandardCharsets.UTF_8);}
 static String digest(Object v)throws Exception{return GoalContract068.digest(v);}
 static String sign(byte[] k,JSONObject v)throws Exception{require(k!=null&&k.length>=32);Mac m=Mac.getInstance("HmacSHA256");m.init(new SecretKeySpec(k,"HmacSHA256"));m.update(utf("BobAI/public-evidence070/recovery1\0"));StringBuilder b=new StringBuilder();for(byte x:m.doFinal(utf(GoalContract068.canonical(v))))b.append(String.format(Locale.ROOT,"%02x",x&255));return b.toString();}
 static JSONObject signed(byte[] k,JSONObject b,boolean aggregate)throws Exception{return new JSONObject().put("body",b).put("mac",sign(k,aggregate?new JSONObject().put("purpose","coordinator070").put("result",b):b));}
 static boolean validMac(byte[] k,JSONObject r,boolean aggregate)throws Exception{JSONObject b=r.getJSONObject("body");return r.length()==2&&MessageDigest.isEqual(utf(r.getString("mac")),utf(sign(k,aggregate?new JSONObject().put("purpose","coordinator070").put("result",b):b)));}
 static final class Criterion {final String id,kind;final List<String> text;Criterion(String id,String kind,String... text){this.id=id;this.kind=kind;this.text=Collections.unmodifiableList(Arrays.asList(text.clone()));}}
 static final class Goal {final String scope,question,topic;final List<Criterion> criteria;final List<String> urls;final boolean accepted;Goal(String scope,String question,String topic,List<Criterion> criteria,List<String> urls,boolean accepted){this.scope=scope;this.question=question;this.topic=topic;this.criteria=Collections.unmodifiableList(new ArrayList<>(criteria));this.urls=Collections.unmodifiableList(new ArrayList<>(urls));this.accepted=accepted;}}
 static final class Permit {final String goalSha,scope;final long generation;final boolean accepted;private boolean consumed;Permit(String g,String s,long n,boolean a){goalSha=g;scope=s;generation=n;accepted=a;}synchronized void use(BooleanSupplier active){require(accepted&&!consumed&&active.getAsBoolean());consumed=true;}}
 static final class Observation {final String url,type;final byte[] raw;final List<String> documentRows;Observation(String u,String t,byte[] b,List<String> r){require(b!=null&&b.length>0&&b.length<=CAP&&r!=null&&r.size()<=300);url=u;type=t;raw=b.clone();documentRows=Collections.unmodifiableList(new ArrayList<>(r));}}
 interface Reader {Observation read(String approvedUrl)throws Exception;}
 static final class Result {final String text;final JSONObject anchor,receipt;Result(String t,JSONObject a,JSONObject r){text=t;anchor=a;receipt=r;}}
 static JSONObject goalRecord(Goal g)throws Exception{
  require(g!=null&&g.accepted&&g.scope!=null&&g.question!=null&&g.topic!=null&&g.scope.length()>0&&g.scope.length()<=600&&g.question.length()>0&&g.question.length()<=350&&g.topic.length()>0&&g.topic.length()<=600&&g.criteria.size()>=1&&g.criteria.size()<=3&&g.urls.size()==2);
  JSONArray cs=new JSONArray();Set<String> ids=new HashSet<>();for(Criterion c:g.criteria){require(c.id.matches("[A-Za-z][A-Za-z0-9_-]{0,47}")&&ids.add(c.id));boolean literal="literal".equals(c.kind);require(literal||"measure".equals(c.kind));require(c.text.size()==(literal?1:3));for(String s:c.text)require(s!=null&&s.length()<=300);require(literal?!c.text.get(0).isEmpty():!c.text.get(1).isEmpty()&&(!c.text.get(0).isEmpty()||!c.text.get(2).isEmpty()));cs.put(new JSONObject().put("id",c.id).put("kind",c.kind).put("text",new JSONArray(c.text)));}
  for(String u:g.urls)PublicWeb.validate(new java.net.URI(u));
  return new JSONObject().put("scope",g.scope).put("question_sha",digest(g.question)).put("topic_sha",digest(g.topic)).put("criteria",cs).put("urls",new JSONArray(g.urls));
 }
 static boolean existingRoute(Goal g){
  try{String q=g.question,t=g.topic;String[] route=DirectCompare055.requested(q);
   if(route==null||route.length!=3||!route[0].equals(g.urls.get(0))||!route[1].equals(g.urls.get(1))||!route[2].equals(t)||PersonalMemory.sensitive(q)||!ProjectReadPolicy.scrub(q).equals(q)||GoalPublicResearch068.VETO.matcher(ResearchPolicy.fold(q)).find()||GoalPublicResearch068.VETO.matcher(ResearchPolicy.fold(t)).find()||GoalPublicResearch068.addressLookup(q,t))return false;
   for(char c:q.toCharArray())if(c<32)return false;return true;
  }catch(Exception e){return false;}
 }
 static Set<String> blocks=new HashSet<>(Arrays.asList("div","p","li","section","article","main","ul","ol","table","tr","td","th","dl","dt","dd","pre","blockquote","br","hr"));
 static List<String> rows(String html){
  require(utf(html).length<=2*1024*1024);Parser parser=Parser.htmlParser().setTrackErrors(100);Document doc=parser.parseInput(html,"");require(parser.getErrors().size()<100);
  for(org.jsoup.parser.ParseError err:parser.getErrors())require(!err.getErrorMessage().toLowerCase(Locale.ROOT).contains("duplicate attribute"));
  doc.select("title,head,script,style,noscript,template,svg,iframe,nav,footer,aside,header,form,[hidden],[role=navigation],[role=banner],[role=contentinfo],[role=complementary]").remove();
  for(Element e:doc.select("[style],[aria-hidden]"))if(e.attr("aria-hidden").trim().equalsIgnoreCase("true")||Pattern.compile("display\\s*:\\s*none|visibility\\s*:\\s*hidden",Pattern.CASE_INSENSITIVE).matcher(e.attr("style")).find())e.remove();
  for(Element e:doc.select("h1,h2,h3,h4,h5,h6"))e.tagName("br").empty();
  Element root=doc.selectFirst("main,[role=main],[itemprop=articleBody]");if(root==null)root=doc.body();
  LinkedHashSet<String> rows=new LinkedHashSet<>();StringBuilder buf=new StringBuilder();boolean[] truncated={false};
  Runnable flush=()->{String v=buf.toString().trim();buf.setLength(0);int c=v.codePointCount(0,v.length());if(!truncated[0]&&c>=3&&c<=340&&rows.size()<300)rows.add(v);truncated[0]=false;};
  NodeTraversor.traverse(new NodeVisitor(){public void head(Node n,int d){if(n instanceof Element&&blocks.contains(((Element)n).normalName()))flush.run();if(n instanceof TextNode){String[] parts=((TextNode)n).getWholeText().split("\\n\\s*\\n",-1);for(int ii=0;ii<parts.length;ii++){if(ii>0)flush.run();String part=parts[ii];if(truncated[0])continue;String v=part.replaceAll("[\\s\\p{Z}]+"," ");if(v.startsWith(" ")&&(buf.length()==0||buf.charAt(buf.length()-1)==' '))v=v.substring(1);if(buf.length()+v.length()>18000){truncated[0]=true;continue;}buf.append(v);}}}public void tail(Node n,int d){if(n instanceof Element&&blocks.contains(((Element)n).normalName()))flush.run();}},root);flush.run();return new ArrayList<>(rows);}

 static final Pattern MEASURE=Pattern.compile("(?<!\\S)([0-9]{1,9}(?:[.,][0-9]{1,2})?) ?(KiB|MiB|GiB|KB|MB|GB|TB|MHz|GHz|Hz|fps|FPS|ms|s|kg|km|zł|PLN|%)(?=$|[ .,!?;:])");
 static final Pattern MODIFIED=Pattern.compile("(?:[-+−±∓~≈<>≤≥]|[0-9] ?[–—]|(?<![\\p{L}\\p{N}_])(?:minus|plus)) ?$",Pattern.CASE_INSENSITIVE|Pattern.UNICODE_CASE);
 static Object[] measure(String line){Matcher m=MEASURE.matcher(line);if(!m.find())return null;String before=line.substring(0,m.start()),after=line.substring(m.end());if(MODIFIED.matcher(before.substring(Math.max(0,before.length()-12))).find()||after.trim().matches("(?s)^[/⁄∕].*")||(before+after).codePoints().anyMatch(Character::isDigit))return null;return new Object[]{Arrays.asList(before,m.group(2),after),new java.math.BigDecimal(m.group(1).replace(',','.'))};}


 static JSONObject capture(byte[] key,Goal g,String url,Observation o,long now)throws Exception{
  require(o!=null&&url.equals(o.url)&&o.type!=null&&o.type.split(";",2)[0].trim().equalsIgnoreCase("text/html"));
  String base=PageCharset059.decode(o.raw,"text/html");require(base.equals(PageCharset059.decode(o.raw,o.type)));List<String> strict=rows(base);strict.retainAll(o.documentRows.subList(0,Math.min(128,o.documentRows.size())));strict=new ArrayList<>(strict.subList(0,Math.min(24,strict.size())));require(!strict.isEmpty());
  String rawSha=ArtifactPhoto.sha(o.raw);JSONObject origin=new JSONObject().put("url",url).put("raw_sha",rawSha);JSONObject source=new JSONObject(origin.toString()).put("rows",new JSONArray(strict)).put("origin_sha",digest(origin));
  JSONObject b=new JSONObject().put("version",1).put("scope",g.scope).put("topic_sha",digest(g.topic)).put("capture_question_sha",digest(g.question)).put("captured_ms",now).put("expires_ms",now+TTL).put("sources",new JSONArray().put(source));
  require(GoalContract068.bounded(b,60000));return signed(key,b,false);
 }
 static JSONObject span(JSONObject r,int row,int start,int end)throws Exception{
  JSONObject s=r.getJSONObject("body").getJSONArray("sources").getJSONObject(0);String text=s.getJSONArray("rows").getString(row);require(start>=0&&start<end&&end<=text.codePointCount(0,text.length()));String selected=text.substring(text.offsetByCodePoints(0,start),text.offsetByCodePoints(0,end));
  return new JSONObject().put("source",0).put("row",row).put("start",start).put("end",end).put("body_sha",digest(new JSONObject().put("url",s.getString("url")).put("row",row).put("body",text))).put("span_sha",digest(selected)).put("origin_sha",s.getString("origin_sha"));
 }
 static JSONArray evaluate(Goal g,JSONArray receipts)throws Exception{
  JSONArray values=new JSONArray();
  for(Criterion c:g.criteria){JSONArray ev=new JSONArray();Set<String> distinct=new HashSet<>();int found=0;
   for(int i=0;i<receipts.length();i++){JSONObject receipt=receipts.getJSONObject(i),s=receipt.getJSONObject("body").getJSONArray("sources").getJSONObject(0);JSONArray rows=s.getJSONArray("rows");
    for(int j=0;j<rows.length();j++){String row=rows.getString(j);int start=0,end=row.codePointCount(0,row.length());
     if(c.kind.equals("literal")){int at=row.indexOf(c.text.get(0));if(at<0)continue;start=row.codePointCount(0,at);end=start+c.text.get(0).codePointCount(0,c.text.get(0).length());}
     else{Object[] m=measure(row);if(m==null||!c.text.equals(m[0]))continue;distinct.add(((java.math.BigDecimal)m[1]).stripTrailingZeros().toPlainString());}
     found++;if(ev.length()<6)ev.put(new JSONObject().put("ref",span(receipt,j,start,end)).put("url",s.getString("url")).put("context",row).put("receipt_id",digest(receipt)));
    }
   }String state=found==0?"unknown":found>6?"unknown_limited":distinct.size()>1?"conflicting_declarations":"observed_context_only";
   values.put(new JSONObject().put("id",c.id).put("state",state).put("evidence",ev));
  }return values;
 }
 static String completion(JSONArray c)throws Exception{for(int i=0;i<c.length();i++)if(c.getJSONObject(i).getString("state").startsWith("unknown"))return "missing_criteria";return "all_criteria_observed";}
 static boolean verify(byte[] k,Goal g,JSONObject receipt,long now)throws Exception{
  JSONObject b=receipt.getJSONObject("body"),r=goalRecord(g);require(validMac(k,receipt,true)&&Boolean.FALSE.equals(b.get("truth_verified"))&&digest(r).equals(b.getString("goal_sha"))&&g.scope.equals(b.getString("scope"))&&r.getString("question_sha").equals(b.getString("question_sha")));
  long at=b.getLong("captured_ms");require(at>=0&&now>=at&&now-at<TTL);JSONArray a=b.getJSONArray("attempts"),s=b.getJSONArray("source_receipts");require(a.length()==2&&s.length()<=2);
  int pos=0;for(int i=0;i<2;i++){JSONObject attempt=a.getJSONObject(i);require(g.urls.get(i).equals(attempt.getString("url")));if(!attempt.getString("state").equals("body_captured")){require(attempt.getString("state").equals("missing_capture"));continue;}
   JSONObject item=s.getJSONObject(pos++),p=item.getJSONObject("body");require(validMac(k,item,false)&&p.getInt("version")==1&&g.scope.equals(p.getString("scope"))&&r.getString("topic_sha").equals(p.getString("topic_sha"))&&r.getString("question_sha").equals(p.getString("capture_question_sha"))&&p.getLong("captured_ms")==at&&p.getLong("expires_ms")==at+TTL&&p.getJSONArray("sources").length()==1&&g.urls.get(i).equals(p.getJSONArray("sources").getJSONObject(0).getString("url")));
  }require(pos==s.length());
  JSONArray expected=evaluate(g,s);require(GoalContract068.canonical(expected).equals(GoalContract068.canonical(b.getJSONArray("criteria")))&&completion(expected).equals(b.getString("completion")));return true;
 }
 static Result run(boolean enabled,Goal g,Permit permit,String scope,long generation,byte[] key,long now,BooleanSupplier current,Reader reader)throws Exception{
  if(!enabled)return null;
  require(current!=null&&current.getAsBoolean()&&reader!=null&&permit!=null&&permit.accepted&&generation>=0&&permit.generation==generation&&scope.equals(permit.scope)&&scope.equals(g.scope)&&now>=0&&now<=Long.MAX_VALUE-TTL&&key!=null&&key.length>=32);
  JSONObject record=goalRecord(g);require(digest(record).equals(permit.goalSha)&&existingRoute(g));permit.use(current);
  JSONArray attempts=new JSONArray(),captureAttempts=new JSONArray(),receipts=new JSONArray();
  for(String url:g.urls){ResearchStop059.check();require(current.getAsBoolean());String state="read_unavailable";
   try{Observation o=reader.read(url);ResearchStop059.check();require(current.getAsBoolean());receipts.put(capture(key,g,url,o,now));state="body_captured";}
   catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){ResearchStop059.check();require(current.getAsBoolean());}
   captureAttempts.put(new JSONObject().put("url",url).put("state",state.equals("body_captured")?state:"missing_capture"));attempts.put(new JSONObject().put("url",url).put("state",state));
  }
  ResearchStop059.check();require(current.getAsBoolean());JSONArray criteria=evaluate(g,receipts);
  JSONObject b=new JSONObject().put("goal_sha",digest(record)).put("scope",g.scope).put("question_sha",record.getString("question_sha")).put("criteria",criteria).put("attempts",captureAttempts).put("source_receipts",receipts).put("truth_verified",false).put("completion",completion(criteria)).put("captured_ms",now);require(GoalContract068.bounded(b,110000));JSONObject receipt=signed(key,b,true);require(verify(key,g,receipt,now));
  JSONArray summaries=new JSONArray();StringBuilder text=new StringBuilder("Odczytane materiały: nie potwierdziłem prawdziwości ani kompletnej odpowiedzi.");
  for(int i=0;i<criteria.length();i++){JSONObject c=criteria.getJSONObject(i);String state=c.getString("state");JSONArray refs=new JSONArray(),ev=c.getJSONArray("evidence");text.append("\n").append(c.getString("id")).append(": ").append(state.equals("unknown")?"brak odczytanego dowodu":state.equals("unknown_limited")?"zbyt wiele kontekstów do pewnego porównania":state.equals("conflicting_declarations")?"sprzeczne deklaracje w tym samym kontekście":"odczytany kontekst, nie potwierdzony fakt");
   for(int j=0;j<ev.length();j++){JSONObject e=ev.getJSONObject(j);text.append("\n„").append(e.getString("context")).append("” — ").append(e.getString("url"));refs.put(new JSONObject().put("url",e.getString("url")).put("ref",e.getJSONObject("ref")).put("receipt_id",e.getString("receipt_id")));}
   summaries.put(new JSONObject().put("id",c.getString("id")).put("state",state).put("refs",refs));
  }if(receipts.length()!=2)text.append("\nNie udało się odczytać wszystkich wskazanych adresów; nie zgaduję brakujących treści.");
  JSONObject a=new JSONObject().put("kind","public_capture070_HOLD").put("status","inconclusive").put("truth_verified",false).put("question_sha",record.getString("question_sha")).put("goal_sha",digest(record)).put("receipt_id",digest(receipt)).put("attempts",attempts).put("criteria",summaries);
  ResearchStop059.check();require(current.getAsBoolean());return new Result(text.toString(),a,receipt);
 }
}
