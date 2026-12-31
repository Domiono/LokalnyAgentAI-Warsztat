package pl.localagent.ai;
import java.util.*;
import java.util.regex.*;
import java.net.URI;
import org.json.*;
/** HOLD, no UI/model/network authority. Object discovery candidates are not evidence. */
final class OfficialSymbolDiscovery070 {
 static final boolean DEFAULT_ENABLED=false;
 interface Current { boolean accepted(String hash)throws Exception; }
 interface InventoryReader { PublicWeb.Inventory read(String root)throws Exception; }
 static final class Plan {
  final String scope,question,query,route,sha;final long turn,generation;
  Plan(String s,long t,long g,String q,String query,String route,boolean accepted)throws Exception{
   if(!accepted||s==null||s.isEmpty()||s.length()>128||t<=0||g<0||!GoalPublicResearch068.authorized(q,query,route))throw new IllegalArgumentException("Unaccepted public discovery");
   scope=s;turn=t;generation=g;question=q;this.query=query;this.route=route;
   sha=GoalContract068.digest(new JSONObject().put("scope",s).put("turn",t).put("generation",g).put("question_sha",GoalContract068.digest(q)).put("query_sha",GoalContract068.digest(query)).put("route",route));
  }
 }
 static void current(Plan p,Current c)throws Exception{
  ResearchStop059.check();
  if(p==null||c==null||!c.accepted(p.sha)||!GoalPublicResearch068.authorized(p.question,p.query,p.route))throw new IllegalArgumentException("Stale public discovery");
 }
 private static final Pattern IDENT=Pattern.compile("(?<![\\p{L}\\p{N}_])(?:[A-Za-z][A-Za-z0-9]*(?:[._][A-Za-z0-9_]+)+|[A-Za-z]+[A-Z][A-Za-z0-9]*|[A-Za-z]+[0-9][A-Za-z0-9]*)");
 static List<OfficialDocs.Row> rank(String question,String query,List<OfficialDocs.Row> rows){
  Set<String> symbols=new HashSet<>();Matcher m=IDENT.matcher(question);while(m.find())symbols.add(m.group().toLowerCase(Locale.ROOT));
  Set<String> terms=ResearchPolicy.terms(query);
  List<OfficialDocs.Row> standard=new ArrayList<>();for(OfficialDocs.Row r:rows)if(r.kind.equals("std:doc")||r.kind.equals("std:label"))standard.add(r);
  Map<String,OfficialDocs.Row> best=new HashMap<>();Map<String,Integer> scores=new HashMap<>();
  for(OfficialDocs.Row r:OfficialDocs.select(standard,query)){best.put(r.url,r);scores.put(r.url,1);}
  int count=0;for(OfficialDocs.Row row:rows){
   if((count++&127)==0)ResearchStop059.check();
   String name=row.name.toLowerCase(Locale.ROOT),terminal=name.substring(name.lastIndexOf('.')+1);
   Set<String> words=new HashSet<>(Arrays.asList((name+" "+row.label.toLowerCase(Locale.ROOT)).split("[^a-z0-9]+")));words.remove("");
   boolean exact=false;for(String x:symbols)if(x.equals(name)||x.equals(terminal)||words.contains(x)){exact=true;break;}
   Set<String> overlap=new HashSet<>(terms);overlap.retainAll(words);
   if(!exact&&overlap.size()<2)continue;
   int score=(exact?100:0)+overlap.size()*4;if(score>scores.getOrDefault(row.url,0)){best.put(row.url,row);scores.put(row.url,score);}
  }
  List<OfficialDocs.Row> out=new ArrayList<>(best.values());out.sort((a,b)->{int cmp=Integer.compare(scores.get(b.url),scores.get(a.url));return cmp==0?a.url.compareTo(b.url):cmp;});
  return new ArrayList<>(out.subList(0,Math.min(2,out.size())));
 }
 static List<OfficialDocs.Row> discover(boolean enabled,Plan p,Current c,InventoryReader read)throws Exception{
  if(!enabled)return Collections.emptyList();
  current(p,c);List<List<OfficialDocs.Row>> groups=new ArrayList<>();
  for(OfficialDocs.Root root:OfficialDocs.roots(p.query)){
   current(p,c);
   try{
    PublicWeb.Inventory inv=read.read(root.url);current(p,c);
    URI requested=new URI(root.url),actual=new URI(inv.root);PublicWeb.validate(actual);
    if(!requested.getHost().equals(actual.getHost()))continue;
    List<OfficialDocs.Row> rows=OfficialDocs.parse(inv.root,inv.data,ResearchStop059::check,true);current(p,c);
    groups.add(rank(p.question,p.query,rows));
   }catch(ResearchStop059.Cancelled e){throw e;}catch(Exception e){current(p,c);}
  }
  List<OfficialDocs.Row> out=new ArrayList<>();Set<String> seen=new HashSet<>();
  for(int i=0;i<2;i++)for(List<OfficialDocs.Row> g:groups)if(i<g.size()&&out.size()<5&&seen.add(g.get(i).url))out.add(g.get(i));
  current(p,c);return out;
 }
}
