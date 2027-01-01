package pl.localagent.ai;
import java.util.*;
import java.util.function.LongSupplier;
import java.net.URI;
import java.security.*;
import org.json.*;
import org.jsoup.nodes.*;
/** HOLD host-only linked visible document evidence, no automatic public effect. */
final class LinkedSection070 {
 static final int CAP=2*1024*1024,MAX_LINKS=64;
 static final long TTL=600000L;
 private static final String DOMAIN="BobAI/public-evidence070/recovery1\u0000";
 interface Current{boolean accepted(String sha)throws Exception;}
 interface Reader{PublicWeb.Page read(String address,PublicWeb.CaptureHtml070 capture)throws Exception;}
 static void req(boolean b){if(!b)throw new IllegalArgumentException("Unverified linked section");}
 static final class Scope{
  final String session,root,sourceUrl;final long turn;final boolean accepted;
  Scope(String s,long t,String r,String u,boolean a){session=s;turn=t;root=r;sourceUrl=u;accepted=a;}
  JSONObject record()throws Exception{
   req(accepted&&session!=null&&!session.isEmpty()&&session.length()<=128&&turn>0&&root!=null&&root.endsWith("/")&&sourceUrl!=null&&sourceUrl.startsWith(root));
   URI u=new URI(sourceUrl),r=new URI(root);PublicWeb.validate(u);PublicWeb.validate(r);req(u.getHost().equals(r.getHost()));
   return new JSONObject().put("session",session).put("turn",turn).put("root",root).put("source_url",sourceUrl);
  }
 }
 static final class Source{
  final String requested,actual;private final byte[] raw;
  Source(String r,String a,byte[] b){req(b!=null&&b.length>0&&b.length<=CAP);requested=r;actual=a;raw=b.clone();}
 }
 static String digest(Object v)throws Exception{return GoalContract068.digest(v);}
 static String signature(Portable070.MacProvider key,JSONObject b)throws Exception{
  byte[] tag=key.sign(Portable070.utf8(DOMAIN+GoalContract068.canonical(b)));req(tag!=null&&tag.length==32);return Portable070.hex(tag);
 }
 static JSONObject signed(Portable070.MacProvider key,String purpose,JSONObject b)throws Exception{return new JSONObject().put("body",b).put("mac",signature(key,new JSONObject().put("purpose",purpose).put("result",b)));}
 static String[] resolve(Scope scope,String href)throws Exception{
  scope.record();req(href!=null&&!href.isEmpty()&&href.length()<=800&&href.matches("[\\x21-\\x7e]+")&&!href.contains("\\")&&!href.contains("?"));
  URI u=new URI(scope.sourceUrl).resolve(href);String fragment=u.getRawFragment();req(fragment!=null&&fragment.matches("[A-Za-z0-9_.-]{1,160}"));
  String address=u.toString().substring(0,u.toString().lastIndexOf('#'));URI target=new URI(address);PublicWeb.validate(target);req(target.getHost().equals(new URI(scope.root).getHost())&&address.startsWith(scope.root));
  return new String[]{address,fragment};
 }
 static JSONArray links(Scope scope,Source source)throws Exception{
  scope.record();req(source!=null&&scope.sourceUrl.equals(source.actual)&&scope.sourceUrl.equals(source.requested));
  String src=PageCharset059.decode(source.raw,"text/html");Document doc=TargetEvidence070.parse(src);
  Element main=doc.selectFirst("main,[role=main],[itemprop=articleBody]");if(main==null)main=doc.body();
  JSONArray out=new JSONArray();Set<String> seen=new HashSet<>();int visited=0;
  for(Element a:main.select("a[href]")){
   if((visited++&127)==0)ResearchStop059.check();req(visited<=10000);
   if(TargetEvidence070.hidden(a))continue;
   boolean hiddenChild=false;for(Element child:a.getAllElements())if(child!=a&&TargetEvidence070.hidden(child))hiddenChild=true;if(hiddenChild)continue;
   Element block=a.parent();while(block!=null&&TargetEvidence070.within(block,main)&&!Arrays.asList("p","li","dd").contains(block.normalName()))block=block.parent();
   if(block==null||!TargetEvidence070.within(block,main)||TargetEvidence070.hidden(block))continue;
   boolean nested=false;for(Element child:block.getAllElements())if(child!=block&&Arrays.asList("p","li","dd").contains(child.normalName())&&!TargetEvidence070.hidden(child))nested=true;
   if(nested)continue;String label=a.text().trim();if(label.codePointCount(0,label.length())<3||label.codePointCount(0,label.length())>100)continue;
   String html="<html><body><main>"+block.outerHtml()+"</main></body></html>";if(PublicCaptureBridge070.utf(html).length>CAP)continue;
   List<String> rows=PublicCaptureBridge070.rows(html);rows.retainAll(VisibleEvidence.extract(html));
   List<String> matched=new ArrayList<>();for(String r:rows)if(r.codePointCount(0,r.length())>=12&&r.indexOf(label)>=0&&r.indexOf(label)==r.lastIndexOf(label))matched.add(r);
   if(matched.size()!=1)continue;String context=matched.get(0);int pos=context.indexOf(label),start=context.codePointCount(0,pos),end=start+label.codePointCount(0,label.length());
   String[] target;try{target=resolve(scope,a.attr("href"));}catch(Exception invalid){continue;}
   JSONObject row=new JSONObject().put("url",target[0]).put("fragment",target[1]).put("label",label).put("context",context).put("start",start).put("end",end).put("context_sha",digest(context)).put("label_sha",digest(label));
   if(seen.add(GoalContract068.canonical(row))){req(out.length()<MAX_LINKS);out.put(row);}
  }return out;
 }
 static JSONObject offer(Portable070.MacProvider key,Scope scope,Source source,long now,Current active,boolean enabled,boolean explicitEvent)throws Exception{
  req(enabled&&explicitEvent&&active!=null&&now>=0&&now<=Long.MAX_VALUE-TTL);String sha=digest(scope.record());req(active.accepted(sha));JSONArray rows=links(scope,source);req(active.accepted(sha));
  JSONObject body=new JSONObject().put("kind","linked_section_offer070_HOLD").put("scope_sha",sha).put("source_url",scope.sourceUrl).put("source_raw_sha",ArtifactPhoto.sha(source.raw)).put("captured_ms",now).put("expires_ms",now+TTL).put("links",rows).put("network_attempted",false);
  req(GoalContract068.bounded(body,70000));return signed(key,"linked_section_offer070",body);
 }
 static final class Follow {
  private final Portable070.MacProvider key;private final Scope scope;private final Source source;
  private final Current active;private final LongSupplier now;private final String scopeSha,planSha;private final long expiry;
  private final JSONObject link,plan;private final PublicCaptureBridge070.Goal goal;private final TargetEvidence070.Target target;private boolean used;
  Follow(Portable070.MacProvider k,Scope s,Source source,JSONObject offer,int index,String question,String symbol,List<PublicCaptureBridge070.Criterion> criteria,Current a,LongSupplier n,boolean enabled)throws Exception{
   req(enabled&&a!=null&&n!=null);key=k;scope=s;this.source=source;active=a;now=n;scopeSha=digest(s.record());req(active.accepted(scopeSha));
   JSONObject b=offer.getJSONObject("body");req(MessageDigest.isEqual(Portable070.unhex(offer.getString("mac")),Portable070.unhex(signature(key,new JSONObject().put("purpose","linked_section_offer070").put("result",b)))));
   long at=b.getLong("captured_ms");expiry=b.getLong("expires_ms");req(b.getString("scope_sha").equals(scopeSha)&&b.getString("source_url").equals(s.sourceUrl)&&b.getString("source_raw_sha").equals(ArtifactPhoto.sha(source.raw))&&at<=now.getAsLong()&&now.getAsLong()<expiry&&expiry-at==TTL);
   JSONArray rows=b.getJSONArray("links");req(GoalContract068.canonical(rows).equals(GoalContract068.canonical(links(s,source)))&&index>=0&&index<rows.length());
   link=new JSONObject(GoalContract068.canonical(rows.getJSONObject(index)));req(symbol!=null&&symbol.matches("[A-Za-z][A-Za-z0-9_.]{2,100}")&&TargetEvidence070.literal(symbol,question));
   String url=link.getString("url"),fragment=link.getString("fragment");
   target=new TargetEvidence070.Target(s.root,ArtifactPhoto.sha(source.raw),"linked",symbol,url,fragment);
   goal=new PublicCaptureBridge070.Goal(s.session,question,"explicit_linked_document070",criteria,Collections.singletonList(url),true);
   JSONObject record=PublicCaptureBridge070.goalRecord(new PublicCaptureBridge070.Goal(s.session,question,goal.topic,criteria,Arrays.asList("https://example.org/","https://example.com/"),true));record.put("urls",new JSONArray().put(url));
   plan=new JSONObject().put("scope_sha",scopeSha).put("offer_sha",digest(offer)).put("link",link).put("goal",record).put("fragment",fragment).put("symbol",symbol);
   planSha=digest(plan);
  }
  private void current()throws Exception{req(active.accepted(scopeSha)&&now.getAsLong()<expiry);ResearchStop059.check();}
  JSONObject preview()throws Exception{current();return new JSONObject().put("plan",new JSONObject(GoalContract068.canonical(plan))).put("plan_sha",planSha).put("network_required",!target.url.equals(scope.sourceUrl));}
  JSONObject run(String sha,boolean explicitEvent,Reader reader)throws Exception{
   synchronized(this){req(explicitEvent&&!used&&planSha.equals(sha)&&digest(plan).equals(planSha));current();used=true;}
   boolean attempted=false;
   try{
    Source obs=source;
    if(!target.url.equals(scope.sourceUrl)){
     req(reader!=null);final Source[] captured={null};final PublicWeb.Page[] observed={null};attempted=true;
     PublicWeb.Page page=reader.read(target.url,(actual,raw,type,p)->{current();req(captured[0]==null&&actual.equals(target.url)&&p.url.equals(actual)&&type.split(";",2)[0].trim().equalsIgnoreCase("text/html"));captured[0]=new Source(actual,actual,raw);observed[0]=p;});
     current();req(captured[0]!=null&&page==observed[0]&&page.url.equals(target.url));obs=captured[0];
    }
    List<String> rows=TargetEvidence070.visibleRows(obs.raw,target,goal.criteria);req(!rows.isEmpty());current();
    String rawsha=ArtifactPhoto.sha(obs.raw);long at=now.getAsLong();
    JSONObject origin=new JSONObject().put("url",target.url).put("raw_sha",rawsha);
    JSONObject src=new JSONObject(origin.toString()).put("rows",new JSONArray(rows)).put("origin_sha",digest(origin));
    JSONObject b=new JSONObject().put("version",1).put("scope",goal.scope).put("topic_sha",digest(goal.topic)).put("capture_question_sha",digest(goal.question)).put("captured_ms",at).put("expires_ms",at+TTL).put("sources",new JSONArray().put(src));
    req(GoalContract068.bounded(b,60000));JSONObject r=new JSONObject().put("body",b).put("mac",signature(key,b));
    JSONObject out=new JSONObject().put("kind","linked_section070_HOLD").put("plan_sha",planSha).put("prior_reference",link).put("original_source_raw_sha",ArtifactPhoto.sha(source.raw)).put("source_receipt",r).put("criteria",PublicCaptureBridge070.evaluate(goal,new JSONArray().put(r))).put("network_attempted",attempted).put("truth_verified",false);
    req(GoalContract068.bounded(out,160000));current();return signed(key,"linked_section070",out);
   }catch(ResearchStop059.Cancelled stop){throw stop;}catch(Exception error){current();
    JSONObject out=new JSONObject().put("kind","linked_section070_HOLD").put("plan_sha",planSha).put("prior_reference",link).put("source_receipt",JSONObject.NULL).put("criteria",new JSONArray()).put("state","missing_observation").put("network_attempted",attempted).put("truth_verified",false);
    return signed(key,"linked_section070",out);
   }
  }
 }
}
