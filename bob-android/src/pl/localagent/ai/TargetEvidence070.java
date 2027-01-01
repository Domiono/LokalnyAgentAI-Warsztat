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
 static final class Target {
  final String root,inventory,name,symbol,url,fragment;
  Target(String r,String i,String n,String s,String u,String f){root=r;inventory=i;name=n;symbol=s;url=u;fragment=f;}
  JSONObject value()throws Exception{return new JSONObject().put("index_root",root).put("inventory_sha",inventory).put("name",name).put("symbol",symbol).put("url",url).put("fragment",fragment);}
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
}
