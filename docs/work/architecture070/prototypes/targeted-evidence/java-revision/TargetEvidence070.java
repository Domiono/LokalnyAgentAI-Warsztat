package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.util.function.*;
import java.net.URI;
import java.security.*;
import org.json.*;
import org.jsoup.nodes.*;
import org.jsoup.parser.Parser;
/** HOLD: local exact section evidence, no network authority or app route. */
final class TargetEvidence070 {
 static final int CAP=2*1024*1024,MAX_SCOPE_ROWS=512;
 static final Set<String> HEAD=new HashSet<>(Arrays.asList("h1","h2","h3","h4","h5","h6"));
 static final Set<String> TREE=new HashSet<>(Arrays.asList("section","article","div","main"));
 static final Set<String> LEAF=new HashSet<>(Arrays.asList("p","li","dd","dt","pre","blockquote","td","th","div","section","article","main"));
 interface Current{boolean accepted(String sha)throws Exception;}
 static void req(boolean b){if(!b)throw new IllegalArgumentException("Unverified targeted evidence");}
 static boolean literal(String symbol,String text){return Pattern.compile("(?<![A-Za-z0-9_])"+Pattern.quote(symbol)+"(?![A-Za-z0-9_])").matcher(text).find();}
 static final class Plan {
  final String scope,question,query,route;final long turn,generation;final List<PublicCaptureBridge070.Criterion> criteria;final boolean accepted;
  Plan(String s,long t,long g,String q,String query,String route,List<PublicCaptureBridge070.Criterion> c,boolean a){scope=s;turn=t;generation=g;question=q;this.query=query;this.route=route;criteria=Collections.unmodifiableList(new ArrayList<>(c));accepted=a;}
  JSONObject record()throws Exception{
   req(accepted&&scope!=null&&!scope.isEmpty()&&scope.length()<=128&&turn>0&&generation>=0&&GoalPublicResearch068.authorized(question,query,route));
   JSONObject r=PublicCaptureBridge070.goalRecord(new PublicCaptureBridge070.Goal(scope,question,query,criteria,Arrays.asList("https://example.org/","https://example.com/"),true));r.remove("urls");
   return r.put("turn",turn).put("generation",generation).put("route",route);
  }
  PublicCaptureBridge070.Goal goal(String url){return new PublicCaptureBridge070.Goal(scope,question,query,criteria,Collections.singletonList(url),true);}
 }
 static final class Target {
  final String root,inventory,name,symbol,url,fragment;
  Target(String r,String i,String n,String s,String u,String f){root=r;inventory=i;name=n;symbol=s;url=u;fragment=f;}
  JSONObject value()throws Exception{return new JSONObject().put("index_root",root).put("inventory_sha",inventory).put("name",name).put("symbol",symbol).put("url",url).put("fragment",fragment);}
 }
 static List<Target> targets(Plan p,String root,byte[] raw,String symbol)throws Exception{
  p.record();req(symbol!=null&&symbol.matches("[A-Za-z][A-Za-z0-9_.]{2,100}")&&literal(symbol,p.question)&&raw!=null&&raw.length>0&&raw.length<=OfficialDocs.CAP&&OfficialDocs.roots(p.query).stream().anyMatch(x->x.url.equals(root)));
  List<Target> out=new ArrayList<>();Set<String> seen=new HashSet<>();String sha=ArtifactPhoto.sha(raw);
  for(OfficialDocs.Row row:OfficialDocs.parse(root,raw,ResearchStop059::check,true)){
   String terminal=row.name.substring(row.name.lastIndexOf('.')+1);
   if(!(row.name.equals(symbol)||terminal.equals(symbol)||row.label.equals(symbol)))continue;
   if(!row.fragment.isEmpty()&&!row.fragment.matches("[A-Za-z0-9_.-]{1,160}"))continue;
   Target t=new Target(root,sha,row.name,symbol,row.url,row.fragment);
   if(seen.add(GoalContract068.canonical(t.value()))){out.add(t);req(out.size()<=12);}
  }
  out.sort(Comparator.comparing((Target x)->x.url).thenComparing(x->x.fragment).thenComparing(x->x.name));return out;
 }
 static boolean hidden(Element e){
  for(Element p=e;p!=null;p=p.parent()){
   if(VisibleEvidence.tableHiddenSelf(p)||p.normalName().equals("title")||Arrays.asList("navigation","banner","contentinfo","complementary").contains(p.attr("role")))return true;
  }
  return false;
 }
 static boolean within(Element e,Element root){for(Element p=e;p!=null;p=p.parent())if(p==root)return true;return false;}
 static Document parse(String src){
  Parser parser=Parser.htmlParser().setTrackErrors(100);Document doc=parser.parseInput(src,"");doc.outputSettings().prettyPrint(false);req(doc.getAllElements().size()<=100000);
  req(parser.getErrors().size()<100);
  for(org.jsoup.parser.ParseError err:parser.getErrors())req(!err.getErrorMessage().toLowerCase(Locale.ROOT).contains("duplicate attribute"));
  return doc;
 }
 static List<Element> scoped(Document doc,Target t){
  Element main=doc.selectFirst("main,[role=main],[itemprop=articleBody]");if(main==null)main=doc.body();
  List<Element> found=new ArrayList<>();
  if(!t.fragment.isEmpty()){for(Element e:doc.select("[id]"))if(e.id().equals(t.fragment))found.add(e);}
  else for(Element e:doc.select("h1,h2,h3,h4,h5,h6"))if(!hidden(e)&&literal(t.symbol,e.text()))found.add(e);
  req(found.size()==1);Element hit=found.get(0);req(!hidden(hit)&&within(hit,main));
  String tag=hit.normalName();List<Element> selected=new ArrayList<>();
  if(TREE.contains(tag)){selected.add(hit);return selected;}
  if(tag.equals("dt")&&hit.parent()!=null&&hit.parent().normalName().equals("dl")){
   for(Element e=hit;e!=null;e=e.nextElementSibling()){if(e!=hit&&e.normalName().equals("dt"))break;selected.add(e);}return selected;
  }
  if(HEAD.contains(tag)){
   int level=Integer.parseInt(tag.substring(1));for(Element e=hit.nextElementSibling();e!=null;e=e.nextElementSibling()){
    if(HEAD.contains(e.normalName())&&Integer.parseInt(e.normalName().substring(1))<=level)break;
    selected.add(e);
   }return selected;
  }
  throw new IllegalArgumentException("Unsupported actual section");
 }
 static boolean leaf(Element e){
  if(!LEAF.contains(e.normalName())||hidden(e))return false;
  for(Element child:e.getAllElements())if(child!=e&&LEAF.contains(child.normalName())&&!hidden(child))return false;
  return true;
 }
 static List<String> visibleRows(byte[] raw,Target t,List<PublicCaptureBridge070.Criterion> criteria)throws Exception{
  req(raw!=null&&raw.length>0&&raw.length<=CAP);String src=PageCharset059.decode(raw,"text/html");
  Document doc=parse(src);List<Element> scopes=scoped(doc,t);
  // Independently use existing strict capture and actual body reader on each
  // original visible leaf block. Never join separate leaf blocks or turn the
  // heading into a body row. Long/unsupported blocks hold or omit safely.
  LinkedHashSet<String> actual=new LinkedHashSet<>();int visited=0,blocks=0;
  for(Element scope:scopes)for(Element e:scope.getAllElements()){
   if((visited++&127)==0)ResearchStop059.check();req(visited<=10000);
   if(!leaf(e)||HEAD.contains(e.normalName()))continue;
   req(++blocks<=MAX_SCOPE_ROWS);
   String html="<html><body><main>"+e.outerHtml()+"</main></body></html>";
   if(PublicCaptureBridge070.utf(html).length>CAP)continue;
   List<String> strict=PublicCaptureBridge070.rows(html),body=VisibleEvidence.extract(html);strict.retainAll(body);
   for(String row:strict){actual.add(row);req(actual.size()<=MAX_SCOPE_ROWS);}
  }
  List<String> rows=new ArrayList<>(actual);Set<Integer> chosen=new HashSet<>();
  for(PublicCaptureBridge070.Criterion c:criteria){
   int count=0;for(int i=0;i<rows.size()&&count<7;i++){
    String row=rows.get(i);boolean match;
    if(c.kind.equals("literal"))match=row.contains(c.text.get(0));
    else{Object[] m=PublicCaptureBridge070.measure(row);match=m!=null&&c.text.equals(m[0]);}
    if(match){chosen.add(i);count++;}
   }
  }
  List<Integer> order=new ArrayList<>();for(int i=0;i<rows.size();i++)order.add(i);
  order.sort((a,b)->{int cmp=Boolean.compare(literal(t.symbol,rows.get(b)),literal(t.symbol,rows.get(a)));return cmp==0?Integer.compare(a,b):cmp;});
  for(int i:order){if(chosen.size()>=24)break;chosen.add(i);}
  List<String> out=new ArrayList<>();for(int i=0;i<rows.size();i++)if(chosen.contains(i))out.add(rows.get(i));
  return out;
 }
 static JSONObject capture(byte[] key,Plan p,String root,byte[] inventory,Target t,String actualUrl,byte[] raw,long now,Current active,boolean enabled)throws Exception{
  req(enabled&&active!=null&&now>=0&&now<=Long.MAX_VALUE-PublicCaptureBridge070.TTL&&t!=null&&t.url.equals(actualUrl));
  JSONObject record=p.record();String planSha=GoalContract068.digest(record);req(active.accepted(planSha));boolean bound=false;
  String identity=GoalContract068.canonical(t.value());for(Target item:targets(p,root,inventory,t.symbol))if(GoalContract068.canonical(item.value()).equals(identity))bound=true;
  req(bound);List<String> rows=visibleRows(raw,t,p.criteria);req(!rows.isEmpty()&&active.accepted(planSha));
  JSONObject origin=new JSONObject().put("url",t.url).put("raw_sha",ArtifactPhoto.sha(raw));
  JSONObject source=new JSONObject(origin.toString()).put("rows",new JSONArray(rows)).put("origin_sha",GoalContract068.digest(origin));
  JSONObject b=new JSONObject().put("version",1).put("scope",p.scope).put("topic_sha",GoalContract068.digest(p.query)).put("capture_question_sha",GoalContract068.digest(p.question)).put("captured_ms",now).put("expires_ms",now+PublicCaptureBridge070.TTL).put("sources",new JSONArray().put(source));
  req(GoalContract068.bounded(b,60000));JSONObject receipt=PublicCaptureBridge070.signed(key,b,false);
  JSONObject payload=new JSONObject().put("kind","target_evidence070_HOLD").put("plan_sha",planSha).put("target",t.value()).put("source_receipt",receipt).put("criteria",PublicCaptureBridge070.evaluate(p.goal(t.url),new JSONArray().put(receipt))).put("truth_verified",false);
  req(active.accepted(planSha));
  return new JSONObject().put("body",payload).put("mac",PublicCaptureBridge070.sign(key,new JSONObject().put("purpose","target_evidence070").put("result",payload)));
 }
 static boolean verify(byte[] key,Plan p,String root,byte[] inventory,Target t,String url,byte[] raw,JSONObject receipt,long now,Current active,boolean enabled)throws Exception{
  JSONObject body=receipt.getJSONObject("body");long at=body.getJSONObject("source_receipt").getJSONObject("body").getLong("captured_ms");req(at<=now&&now-at<PublicCaptureBridge070.TTL);
  JSONObject exact=capture(key,p,root,inventory,t,url,raw,at,active,enabled);req(GoalContract068.canonical(exact).equals(GoalContract068.canonical(receipt)));return true;
 }
}
