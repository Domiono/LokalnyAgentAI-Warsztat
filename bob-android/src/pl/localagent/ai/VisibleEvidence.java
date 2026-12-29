package pl.localagent.ai;
import java.util.*;
import org.jsoup.Jsoup;
import org.jsoup.nodes.*;
import org.jsoup.select.*;
/** Offline HTML parsing only. Network is still handled by Bob's pinned HTTPS reader. */
final class VisibleEvidence {
 static final int CAP=2*1024*1024,MAX_ROWS=300;
 private static final Set<String> BLOCK=new HashSet<>(Arrays.asList("div","p","li","section","article","main","h1","h2","h3","h4","h5","h6","ul","ol","table","tr","td","th","dl","dt","dd","pre","blockquote","br","hr"));
 static List<String> extract(String html){
  if(html==null||html.length()>CAP)throw new IllegalArgumentException("Dokument przekracza limit odczytu.");
  Document doc=Jsoup.parse(html);
  Element root=doc.selectFirst("main, [role=main], [itemprop=articleBody]");
  if(root==null)root=doc.body();
  if(root==null)return Collections.emptyList();
  root.select("script,style,noscript,template,svg,iframe,nav,footer,aside,header,form,[hidden],[aria-hidden=true],[role=navigation],[role=banner],[role=contentinfo],[role=complementary]").remove();
  for(Element e:root.select("[style]"))if(e.attr("style").toLowerCase(Locale.ROOT).replaceAll("\\s+","").matches("(?s).*(?:display:none|visibility:hidden).*"))e.remove();
  LinkedHashSet<String> rows=new LinkedHashSet<>();StringBuilder buf=new StringBuilder();
  Runnable flush=()->{String v=buf.toString().replaceAll("\\s+"," ").trim();buf.setLength(0);if(v.length()<3)return;while(v.length()>340&&rows.size()<MAX_ROWS){int cut=v.lastIndexOf(' ',340);if(cut<1)cut=340;String row=v.substring(0,cut).trim();if(!row.isEmpty())rows.add(row);v=v.substring(cut).trim();}if(!v.isEmpty()&&rows.size()<MAX_ROWS)rows.add(v);};
  NodeTraversor.traverse(new NodeVisitor(){
   @Override public void head(Node node,int depth){if(rows.size()>=MAX_ROWS)return;if(node instanceof Element&&BLOCK.contains(((Element)node).normalName()))flush.run();if(node instanceof TextNode){String text=((TextNode)node).getWholeText();String[] parts=text.split("\\n\\s*\\n",-1);for(int i=0;i<parts.length;i++){if(i>0)flush.run();if(!parts[i].trim().isEmpty()&&buf.length()<18000){buf.append(' ').append(parts[i].trim());}}}}
   @Override public void tail(Node node,int depth){if(node instanceof Element&&BLOCK.contains(((Element)node).normalName()))flush.run();}
  },root);
  flush.run();return new ArrayList<>(rows);
 }
}
