package pl.localagent.ai;
import java.util.*;
import org.jsoup.Jsoup;
import org.jsoup.nodes.*;
import org.jsoup.select.*;
/** Offline HTML parsing only. Network is still handled by Bob's pinned HTTPS reader. */
final class VisibleEvidence {
 static final int CAP=2*1024*1024,MAX_ROWS=300;
 private static final Set<String> BLOCK=new HashSet<>(Arrays.asList("div","p","li","section","article","main","h1","h2","h3","h4","h5","h6","ul","ol","table","tr","td","th","dl","dt","dd","pre","blockquote","br","hr"));
 static final class Extraction {
  final List<String> rows,format;
  Extraction(List<String> r,List<String> f){rows=r;format=f;}
 }
 static List<String> extract(String html){return detailed(html).rows;}
 static Extraction detailed(String html){
  if(html==null||html.length()>CAP)throw new IllegalArgumentException("Dokument przekracza limit odczytu.");
  Document doc=Jsoup.parse(html);
  Element root=doc.selectFirst("main, [role=main], [itemprop=articleBody]");
  if(root==null)root=doc.body();
  if(root==null)return new Extraction(Collections.emptyList(),Collections.emptyList());
  root.select("script,style,noscript,template,svg,iframe,nav,footer,aside,header,form,[hidden],[aria-hidden=true],[role=navigation],[role=banner],[role=contentinfo],[role=complementary]").remove();
  for(Element e:root.select("[style]"))if(e.attr("style").toLowerCase(Locale.ROOT).replaceAll("\\s+","").matches("(?s).*(?:display:none|visibility:hidden).*"))e.remove();
  LinkedHashSet<String> rows=new LinkedHashSet<>();StringBuilder buf=new StringBuilder();
  Runnable flush=()->{String v=buf.toString().replaceAll("\\s+"," ").trim();buf.setLength(0);if(v.length()<3)return;while(v.length()>340&&rows.size()<MAX_ROWS){int cut=v.lastIndexOf(' ',340);if(cut<1)cut=340;String row=v.substring(0,cut).trim();if(!row.isEmpty())rows.add(row);v=v.substring(cut).trim();}if(!v.isEmpty()&&rows.size()<MAX_ROWS)rows.add(v);};
  NodeTraversor.traverse(new NodeVisitor(){
   @Override public void head(Node node,int depth){if(rows.size()>=MAX_ROWS)return;if(node instanceof Element&&BLOCK.contains(((Element)node).normalName()))flush.run();if(node instanceof TextNode){String text=((TextNode)node).getWholeText();String[] parts=text.split("\\n\\s*\\n",-1);for(int i=0;i<parts.length;i++){if(i>0)flush.run();if(!parts[i].trim().isEmpty()&&buf.length()<18000){buf.append(' ').append(parts[i].trim());}}}}
   @Override public void tail(Node node,int depth){if(node instanceof Element&&BLOCK.contains(((Element)node).normalName()))flush.run();}
  },root);
  flush.run();
  // Search exact visible paragraphs even after the 300 general rows.
  // Never concatenate different blocks or include hidden/script content.
  LinkedHashSet<String> format=new LinkedHashSet<>(),priority=new LinkedHashSet<>();
  for(Element e:root.select("p,dd,li")){
   if(priority.size()>=12&&format.size()>=24)break;
   if(!e.normalName().equals("p")&&e.select("p,dd,li").stream().anyMatch(child->child!=e))continue;
   String text=e.text().trim(),f=text.toLowerCase(Locale.ROOT);
   if(text.length()>1000||text.length()<20)continue;
   if(f.contains("texture")&&(f.contains(".glb")||f.contains(".gltf")||f.contains("separately"))){
    if(priority.size()<12&&((f.contains(".glb")&&f.contains("single")&&f.contains("file"))||(f.contains(".gltf")&&f.contains(".bin"))||(f.contains("gltf")&&f.contains("separately"))))priority.add(text);
    else if(format.size()<24)format.add(text);
   }
  }
  priority.addAll(format);List<String> candidates=new ArrayList<>(priority);return new Extraction(new ArrayList<>(rows),new ArrayList<>(candidates.subList(0,Math.min(24,candidates.size()))));
 }
 static final int MAX_TABLES=2,MAX_ROWS_TABLE=8,MAX_COLS=6,MAX_CELL=80;
 static final class TableCapture{final List<List<List<String>>> tables;final int skipped;final boolean limited;TableCapture(List<List<List<String>>> t,int s,boolean l){tables=t;skipped=s;limited=l;}}
 static final Set<String> SKIP=new HashSet<>(Arrays.asList("head","script","style","noscript","template","svg","iframe","nav","footer","aside","header","form"));
 static boolean tableHiddenSelf(Element e){return SKIP.contains(e.normalName())||e.hasAttr("hidden")||e.attr("aria-hidden").equalsIgnoreCase("true")||e.attr("style").toLowerCase(Locale.ROOT).replaceAll("\\s+","").matches("(?s).*(?:display:none|visibility:hidden).*");}
 static boolean tableHidden(Element e){for(Element p=e;p!=null;p=p.parent())if(tableHiddenSelf(p))return true;return false;}
 static TableCapture captureTables(String raw){
  List<List<List<String>>> tables=new ArrayList<>();int skipped=0;boolean limited=false;
  if(raw==null||raw.length()>2*1024*1024)return new TableCapture(tables,0,true);
  if(!raw.toLowerCase(Locale.ROOT).contains("<table"))return new TableCapture(tables,0,false);
  Document doc=Jsoup.parse(raw);
  for(Element table:doc.select("table")){
   if(tableHidden(table))continue;
   if(tables.size()>=MAX_TABLES){limited=true;break;}
   if(table.select("table").stream().anyMatch(x->x!=table)||table.parents().stream().anyMatch(x->x.normalName().equals("table"))){skipped++;continue;}
   List<List<String>> rows=new ArrayList<>();boolean bad=false,partial=false;int width=-1;
   for(Element tr:table.select("tr")){
    if(tableHidden(tr))continue;
    List<String> cells=new ArrayList<>();
    for(Element cell:tr.children()){
     if(!Arrays.asList("td","th").contains(cell.normalName()))continue;
     if(tableHidden(cell)||(cell.hasAttr("rowspan")&&!cell.attr("rowspan").equals("1"))||(cell.hasAttr("colspan")&&!cell.attr("colspan").equals("1"))||cells.size()>=MAX_COLS){bad=true;break;}
     Element copy=cell.clone();for(Element e:new ArrayList<>(copy.select("*")))if(e!=copy&&tableHiddenSelf(e))e.remove();
     String val=copy.text().replaceAll("\\s+"," ").trim();if(val.length()>MAX_CELL){val=val.substring(0,MAX_CELL);partial=true;}cells.add(val);
    }
    if(bad||cells.size()<2||(width!=-1&&width!=cells.size())){bad=true;break;}
    width=cells.size();if(rows.size()<MAX_ROWS_TABLE)rows.add(cells);else partial=true;
   }
   if(bad||rows.size()<2)skipped++;else{tables.add(rows);limited|=partial;}
  }
  return new TableCapture(tables,skipped,limited);
 }
}
