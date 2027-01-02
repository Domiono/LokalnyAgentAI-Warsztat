package pl.localagent.ai;
import java.util.*;
import java.util.regex.Pattern;
import java.io.IOException;
import java.io.StringReader;
import org.jsoup.Jsoup;
import org.jsoup.parser.Parser;
import org.jsoup.nodes.*;
import org.jsoup.select.*;
/** Offline HTML parsing only. Network is still handled by Bob's pinned HTTPS reader. */
final class VisibleEvidence {
 static final int CAP=2*1024*1024,MAX_ROWS=300,MAX_BLOCK=18000;
 private static final Pattern SPACE=Pattern.compile("[\\s\\p{Z}]+");
 private static final Pattern BREAK=Pattern.compile("\\n\\s*\\n");
 private static final Set<String> BLOCK=new HashSet<>(Arrays.asList("div","p","li","section","article","main","h1","h2","h3","h4","h5","h6","ul","ol","table","tr","td","th","dl","dt","dd","pre","blockquote","br","hr","details","summary"));
 // A wrap must not make a suffix of a quantity into a new verifiable number.
 private static final Pattern UNIT=Pattern.compile(
   "(?:[kmgt]?i?b|[kmgt]?hz|fps|ms|s|kg|g|km|cm|mm|m|zł|pln|eur|usd|"
   +"stopni(?:e|a)?|sekund(?:a|y)?|procent(?:y|ów)?)(?![\\p{L}\\p{N}_])",
   Pattern.CASE_INSENSITIVE|Pattern.UNICODE_CASE);
 private static final Pattern SIGN=Pattern.compile(
   "(?:[-+−±∓~≈<>≤≥–—€$£]|(?<![\\p{L}\\p{N}_])(?:minus|plus))$",Pattern.CASE_INSENSITIVE);
 private static final Pattern RATE=Pattern.compile("[0-9] ?[a-zA-Z]{0,6}(?: ?[/⁄∕])?$");

 private static boolean quantityGap(String text,int at){
  if(at<1||at+1>=text.length())return false;
  char a=text.charAt(at-1),b=text.charAt(at+1);
  if(Character.isDigit(a)&&(Character.isDigit(b)||"-–—%‰‱°€$£".indexOf(b)>=0
      ||UNIT.matcher(text).region(at+1,text.length()).lookingAt()))return true;
  if(Character.isDigit(b)&&SIGN.matcher(text).region(Math.max(0,at-12),at).find())return true;
  if("/⁄∕".indexOf(a)>=0||"/⁄∕".indexOf(b)>=0)
   return RATE.matcher(text).region(Math.max(0,at-16),at).find();
  return a=='°'&&(b=='C'||b=='F');
 }

 private static void chunks(String value,boolean truncated,Set<String> rows){
  int start=0;
  while(start<value.length()&&rows.size()<MAX_ROWS){
   int end=Math.min(start+340,value.length());
   if(end<value.length()||truncated){
    int space=value.lastIndexOf(' ',end),cut=space;
    while(cut>start&&quantityGap(value,cut))cut=value.lastIndexOf(' ',cut-1);
    if(cut>start)end=cut;
    else if(end==value.length())break; // Last token cut by the block budget.
    else if(space>start||Character.isDigit(value.charAt(end-1))||Character.isDigit(value.charAt(end))){
     // No complete quantity fits. Omit it rather than invent a suffix.
     end=value.indexOf(' ',end);
     while(end>=0&&quantityGap(value,end))end=value.indexOf(' ',end+1);
     if(end<0)break;
     start=end+1;
     continue;
    }else if(Character.isHighSurrogate(value.charAt(end-1)))end--;
   }
   String row=value.substring(start,end).trim();
   if(!row.isEmpty())rows.add(row);
   start=end;
   while(start<value.length()&&value.charAt(start)==' ')start++;
  }
 }

 static final class Extraction {
  final List<String> rows, format, headings;
  final List<String[]> anchors;
  List<String[]> sections066=Collections.emptyList(),references068=Collections.emptyList(),internal069=Collections.emptyList();
  final String title;

  Extraction(List<String> rows, List<String> format, List<String> headings, List<String[]> anchors, String title) {
   this.rows=rows; this.format=format; this.headings=headings; this.anchors=anchors; this.title=title;
  }
 }
 static List<String> extract(String html){return detailed(html).rows;}
 private static String clip(String text, int limit) {
  if(text.length()<=limit)return text;
  if(limit>0&&Character.isHighSurrogate(text.charAt(limit-1)))limit--;
  return text.substring(0,limit);
 }
 static Document parse(String html){return parse(html,null);}
 static Document parse(String html,Runnable checkpoint){
  if(html==null||html.length()>CAP)throw new IllegalArgumentException("Dokument przekracza limit odczytu.");
  if(checkpoint==null)return Parser.htmlParser().setTrackErrors(1).parseInput(html,"");
  // jsoup obtains its own blocks. Stop between them without copying or
  // reparsing the document when cancellation arrives during a long read.
  checkpoint.run();
  StringReader source=new StringReader(html){
   @Override public int read(char[] dst,int offset,int length)throws IOException{
    checkpoint.run();
    return super.read(dst,offset,length);
   }
  };
  return Parser.htmlParser().setTrackErrors(1).parseInput(source,"");
 }
 static Extraction detailed(String html){return contentIn(parse(html));}
 static Extraction contentIn(Document doc){return contentIn(doc,()->{});}
 // Prune static collapsed content, including non-element text. Keep only
 // the first direct summary, never fabricate the browser's default label.
 static void closedDetails(Document doc,Runnable checkpoint){
  int visited=0;
  for(Element details:doc.select("details:not([open])")){
   if((visited++&127)==0)checkpoint.run();
   Element first=null;
   for(Element child:details.children())if(child.normalName().equals("summary")){first=child;break;}
   for(Node child:new ArrayList<>(details.childNodes())){
    if((visited++&127)==0)checkpoint.run();
    if(child!=first)child.remove();
   }
  }
 }
 static Extraction contentIn(Document doc,Runnable checkpoint){
  checkpoint.run();
  closedDetails(doc,checkpoint);
  // Remove hidden ancestors before choosing the article. Removing a detached
  // hidden root afterwards would still leave its descendants traversable.
  doc.select("script,style,noscript,template,svg,iframe,dialog:not([open]),[hidden],[aria-hidden=true]").remove();
  for(Element e:doc.select("[style],[aria-hidden]"))if(hiddenSelf(e))e.remove();
  String title=clip(doc.title(),180);
  List<String[]> anchors=new ArrayList<>();
  for(Element link:doc.select("a[href]")){
   if(anchors.size()>=60)break;
   String href=link.attr("href").trim(), label=clip(link.text().trim(),100);
   if(!href.isEmpty()&&!label.isEmpty()&&!href.startsWith("#")&&href.length()<=800)
    anchors.add(new String[]{href,label});
  }
  doc.select("nav,footer,aside,header,form,[role=navigation],[role=banner],[role=contentinfo],[role=complementary]").remove();
  Element root=doc.selectFirst("main, [role=main], [itemprop=articleBody]");
  if(root==null)root=doc.body();
  List<String[]> sections066=SectionEvidence066.collect(root,checkpoint);
  List<String> headings=new ArrayList<>();
  for(Element heading:root.select("h1,h2,h3,h4,h5,h6")){
   if(headings.size()<6){
    String text=clip(heading.text().trim(),200);
    if(text.length()>=3&&!headings.contains(text))headings.add(text);
   }
   // A heading is useful for navigation, never as a paragraph proving a claim.
   heading.tagName("br").empty();
  }
  LinkedHashSet<String> rows=new LinkedHashSet<>();StringBuilder buf=new StringBuilder();
  final boolean[] truncated={false};
  Runnable flush=()->{
   if(buf.length()==0)return;
   String value=buf.toString().trim();
   buf.setLength(0);
   if(value.length()>=3)chunks(value,truncated[0],rows);
   truncated[0]=false;
  };
  NodeTraversor.traverse(new NodeVisitor(){
   int visited;
   @Override public void head(Node node,int depth){
    if((visited++&255)==0)checkpoint.run();
    if(rows.size()>=MAX_ROWS)return;
    if(node instanceof Element&&BLOCK.contains(((Element)node).normalName()))flush.run();
    if(node instanceof TextNode){
     String[] parts=BREAK.split(((TextNode)node).getWholeText(),-1);
     for(int i=0;i<parts.length;i++){
      if(i>0)flush.run();
      if(truncated[0])continue;
      // Inline formatting must not introduce spaces in a name, amount or
      // punctuation. Collapse authored whitespace only, including NBSP.
      String part=SPACE.matcher(parts[i]).replaceAll(" ");
      if(part.startsWith(" ")&&(buf.length()==0||buf.charAt(buf.length()-1)==' '))
       part=part.substring(1);
      if(!part.isEmpty()){
       truncated[0]=part.length()>MAX_BLOCK-buf.length();
       buf.append(clip(part,MAX_BLOCK-buf.length()));
      }
     }
    }
   }
   @Override public void tail(Node node,int depth){
    if(node instanceof Element&&BLOCK.contains(((Element)node).normalName()))flush.run();
   }
  },root);
  flush.run();
  // Search exact visible paragraphs even after the 300 general rows.
  // Never concatenate different blocks or include hidden/script content.
  LinkedHashSet<String> format=new LinkedHashSet<>(),priority=new LinkedHashSet<>();
  int paragraphs=0;
  for(Element e:root.select("p,dd,li")){
   if((paragraphs++&127)==0)checkpoint.run();
   if(priority.size()>=12&&format.size()>=24)break;
   if(!e.normalName().equals("p")&&e.select("p,dd,li").stream().anyMatch(child->child!=e))continue;
   String text=e.text().trim();
   if(text.length()>1000||text.length()<20)continue;
   String f=text.toLowerCase(Locale.ROOT);
   if(f.contains("texture")&&(f.contains(".glb")||f.contains(".gltf")||f.contains("separately"))){
    if(priority.size()<12&&((f.contains(".glb")&&f.contains("single")&&f.contains("file"))||(f.contains(".gltf")&&f.contains(".bin"))||(f.contains("gltf")&&f.contains("separately"))))priority.add(text);
    else if(format.size()<24)format.add(text);
   }
  }
  priority.addAll(format);List<String> candidates=new ArrayList<>(priority);Extraction result=new Extraction(new ArrayList<>(rows),new ArrayList<>(candidates.subList(0,Math.min(24,candidates.size()))),headings,anchors,title);result.sections066=sections066;result.references068=PublicReferences068.raw(root,result.rows,checkpoint);result.internal069=InternalReferences069.raw(root,result.rows,checkpoint);return result;
 }
 static final int MAX_TABLES=2,MAX_ROWS_TABLE=8,MAX_COLS=6,MAX_CELL=80;
 static final class TableCapture{final List<List<List<String>>> tables;final int skipped;final boolean limited;final List<Integer> headerScope075;
  TableCapture(List<List<List<String>>> t,int s,boolean l){this(t,s,l,Collections.emptyList());}
  TableCapture(List<List<List<String>>> t,int s,boolean l,List<Integer> h){tables=t;skipped=s;limited=l;headerScope075=h;}}
 static final Set<String> SKIP=new HashSet<>(Arrays.asList("head","script","style","noscript","template","svg","iframe","nav","footer","aside","header","form"));
 static boolean tableHiddenSelf(Element e){return SKIP.contains(e.normalName())||hiddenSelf(e);}
 static boolean hiddenSelf(Element e){
  // Static inactive dialog: boolean open is presence-based.
  if((e.normalName().equals("dialog")&&!e.hasAttr("open"))||e.hasAttr("hidden")||e.attr("aria-hidden").trim().equalsIgnoreCase("true"))return true;
  if(!e.hasAttr("style"))return false;
  String style=SPACE.matcher(e.attr("style").toLowerCase(Locale.ROOT)).replaceAll("");
  return style.contains("display:none")||style.contains("visibility:hidden");
 }
 static boolean tableHidden(Element e){for(Element p=e;p!=null;p=p.parent())if(tableHiddenSelf(p))return true;return false;}
 static TableCapture captureTables(String raw){
  if(raw==null||raw.length()>CAP)return new TableCapture(new ArrayList<>(),0,true);
  return tablesIn(parse(raw));
 }
 static TableCapture tablesIn(Document doc){return tablesIn(doc,()->{});}
 static TableCapture tablesIn(Document doc,Runnable checkpoint){
  int examined=0;
  checkpoint.run();
  closedDetails(doc,checkpoint);
  List<List<List<String>>> tables=new ArrayList<>();List<Integer> headerScope075=new ArrayList<>();int skipped=0;boolean limited=false;
  boolean cleanHeader075=doc.parser()!=null&&doc.parser().isTrackErrors()&&doc.parser().getErrors().isEmpty();
  for(Element table:doc.select("table")){
   if(tableHidden(table))continue;
   if(tables.size()>=MAX_TABLES){limited=true;break;}
   if(table.select("table").stream().anyMatch(x->x!=table)||table.parents().stream().anyMatch(x->x.normalName().equals("table"))){skipped++;continue;}
   List<List<String>> rows=new ArrayList<>();boolean bad=false,partial=false,firstScope075=cleanHeader075,laterTh075=false;int width=-1;
   for(Element tr:table.select("tr")){
    if((examined++&127)==0)checkpoint.run();
    if(tableHidden(tr))continue;
    List<String> cells=new ArrayList<>();
    for(Element cell:tr.children()){
     if(!Arrays.asList("td","th").contains(cell.normalName()))continue;
     if(rows.isEmpty())firstScope075&=cell.normalName().equals("th")&&cell.hasAttr("scope")&&cell.attr("scope").equals("col");
     else if(cell.normalName().equals("th"))laterTh075=true;
     if(tableHidden(cell)||(cell.hasAttr("rowspan")&&!cell.attr("rowspan").equals("1"))||(cell.hasAttr("colspan")&&!cell.attr("colspan").equals("1"))||cells.size()>=MAX_COLS){bad=true;break;}
     if(rows.size()>=MAX_ROWS_TABLE){cells.add("");continue;}
     Element copy=cell.clone();for(Element e:new ArrayList<>(copy.select("*")))if(e!=copy&&tableHiddenSelf(e))e.remove();
     String val=copy.text().replaceAll("\\s+"," ").trim();if(val.length()>MAX_CELL){val=clip(val,MAX_CELL);partial=true;}cells.add(val);
    }
    if(bad||cells.size()<2||(width!=-1&&width!=cells.size())){bad=true;break;}
    width=cells.size();if(rows.size()<MAX_ROWS_TABLE)rows.add(cells);else partial=true;
   }
   if(bad||rows.size()<2)skipped++;else{tables.add(rows);limited|=partial;if(firstScope075&&!laterTh075&&!partial)headerScope075.add(tables.size());}
  }
  return new TableCapture(tables,skipped,limited,headerScope075);
 }
}
