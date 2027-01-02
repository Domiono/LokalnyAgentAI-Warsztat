package pl.localagent.ai;
import java.util.*;import java.nio.file.*;import java.nio.charset.StandardCharsets;import org.json.*;
public final class TestBodyProvenance079{
 static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);}
 static JSONObject anchor(PublicWeb.Page page)throws Exception{return new JSONObject().put("kind","web").put("url",page.url).put("excerpts",new JSONArray(page.excerpts)).put("page_body_indexes069",PageEvidence.bodyIndexes(page));}
 public static void main(String[] args)throws Exception{
  JSONArray fixtures=new JSONArray(new String(Files.readAllBytes(Paths.get(args[0])),StandardCharsets.UTF_8));List<GroundedEvidence.Source> history=new ArrayList<>();int n=0;
  for(int i=0;i<fixtures.length();i++){
   JSONObject c=fixtures.getJSONObject(i);String url=c.getString("url"),query=c.getString("query"),body=c.getString("body");
   PublicWeb.Page page=PublicWeb.extractPage(url,"<html><head><title>"+c.getString("title")+"</title><meta name='description' content='"+c.getString("description")+"'></head><body><main><p>"+body+"</p><p hidden>"+c.optString("hidden")+"</p></main></body></html>");
   JSONObject row=anchor(page);List<String> bound=PageEvidence.boundRows(row);
   check(bound!=null&&bound.contains(body),"actual body");
   String answer=PageEvidence.result(url,page.excerpts,query,bound);
   history.add(0,new GroundedEvidence.Source(url,page.excerpts,bound));PageEvidence.HistoryResult h=PageEvidence.historySearch(history,query);
   if(c.getString("expected").equals("body"))check(answer.contains(body)&&h.text.contains(body)&&h.sources.contains(url),"positive");
   else check(!h.sources.contains(url)&&!answer.contains(body),"hold");
   JSONArray bad=c.getJSONArray("forbidden");for(int k=0;k<bad.length();k++)check(!answer.contains(bad.getString(k))&&!h.text.contains(bad.getString(k)),"metadata/hidden");
   System.out.println(c.getString("id")+" PASS exact current/history body index");n++;
  }
  String u="https://cedar-catalog.example.org/pump",q="wydajnosc pompy Cedr",m="Wydajnosc pompy Cedr 99 litry";
  JSONObject legacy=new JSONObject().put("kind","web").put("url",u).put("excerpts",new JSONArray(Arrays.asList(m)));
  check(PageEvidence.boundRows(legacy)==null,"legacy null");
  String old=PageEvidence.result(u,Arrays.asList(m),q,null);check(old.contains(m)&&old.contains(PageEvidence.LEGACY_NOTE)&&!old.contains("cytaty ze strony"),"legacy label");
  check(PageEvidence.historySearch(Arrays.asList(new GroundedEvidence.Source(u,Arrays.asList(m),null)),q).text.contains(PageEvidence.LEGACY_NOTE),"legacy history");
  for(String raw:new String[]{"[]","[1]","[0,0]","[true]","[0.0]","null"}){
   JSONObject modern=new JSONObject(legacy.toString()).put("page_body_indexes069",raw.equals("null")?JSONObject.NULL:new JSONArray(raw));
   List<String> rows=PageEvidence.boundRows(modern);check(rows!=null&&rows.isEmpty(),"malformed body "+raw);
   check(!PageEvidence.result(u,Arrays.asList(m),q,rows).contains(m),"no metadata fallback");
   check(PageEvidence.historySearch(Arrays.asList(new GroundedEvidence.Source(u,Arrays.asList(m),rows)),q).sources.isEmpty(),"no history fallback");
  }
  JSONObject malformed=new JSONObject(legacy.toString()).put("citation_indexes",new JSONArray("[0]")).put("body_indexes",new JSONArray("[1]"));
  check(PageEvidence.boundRows(malformed).isEmpty(),"malformed research");
  System.out.println("PASS "+n+" real existing parser cases + 7 malformed/empty + legacy label no body proof; managed JVM not native.");
 }
}
