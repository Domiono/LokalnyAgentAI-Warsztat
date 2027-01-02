package pl.localagent.ai;
import java.util.*;import java.nio.file.*;import java.nio.charset.StandardCharsets;import org.json.*;
public final class TestGroundedBody079{
 static void check(boolean ok,String name){if(!ok)throw new AssertionError(name);}
 static GroundedEvidence.Source bound(PublicWeb.Page page)throws Exception{JSONObject row=new JSONObject().put("kind","web").put("url",page.url).put("excerpts",new JSONArray(page.excerpts)).put("page_body_indexes069",PageEvidence.bodyIndexes(page));return new GroundedEvidence.Source(page.url,page.excerpts,PageEvidence.boundRows(row));}
 public static void main(String[] args)throws Exception{
  String q="ile za 2 doby, kaucja i 1 porcje proszku?";int pass=0;
  JSONArray cases=new JSONArray(new String(Files.readAllBytes(Paths.get(args[0])),StandardCharsets.UTF_8));
  for(int i=0;i<cases.length();i++){
   JSONObject c=cases.getJSONObject(i);JSONArray pages=c.getJSONArray("pages");List<GroundedEvidence.Source> all=new ArrayList<>();
   for(int k=0;k<pages.length();k++){JSONObject x=pages.getJSONObject(k);String url="https://"+c.getString("host")+x.getString("path");PublicWeb.Page page=PublicWeb.extractPage(url,"<html><head><title>"+x.getString("title")+"</title></head><body><main><p>"+x.getString("body")+"</p><p hidden>"+x.optString("hidden")+"</p></main></body></html>");all.add(0,bound(page));}
   List<GroundedEvidence.Source> selected=GroundedEvidence.select(all,q,"");String answer=GroundedMath.answer(selected,q,"");boolean expected=!c.isNull("expected");
   check((answer!=null)==expected,c.getString("id")+" answer gate");
   if(expected)check(answer.contains("Łącznie przy odbiorze: "+c.getString("expected")+" zł"),"total");
   check(selected.size()==3,"sources count");
   for(int k=0;k<3;k++)check(selected.get(k).url.equals(all.get(k).url)&&selected.get(k).rows.equals(all.get(k).actualRows),"body exact");
   if(expected)check(answer.contains("[S3]")&&answer.contains("[S2]")&&answer.contains("[S1]"),"citations");
   for(int k=0;k<c.getJSONArray("forbidden").length();k++){String bad=c.getJSONArray("forbidden").getString(k);for(GroundedEvidence.Source s:selected)check(!s.rows.toString().contains(bad),"metadata");}
   System.out.println(c.getString("id")+" PASS exact parsed body and "+(expected?"total "+c.getString("expected"):"HOLD"));pass++;
  }
  List<String> old=Arrays.asList("Doba 24 PLN","Kaucja 77 PLN","Porcja proszku 12 PLN");
  for(List<String> proof:Arrays.asList(null,Collections.<String>emptyList())){
   GroundedEvidence.Source legacy=new GroundedEvidence.Source("https://old.example.org/price",old,proof);
   check(GroundedEvidence.select(Arrays.asList(legacy),q,"").isEmpty(),"old/empty proof hold");
  }
  JSONObject malformed=new JSONObject().put("kind","web").put("url","https://old.example.org/price").put("excerpts",new JSONArray(old)).put("page_body_indexes069",new JSONArray("[0,1,1]"));
  check(GroundedEvidence.select(Arrays.asList(new GroundedEvidence.Source(malformed.getString("url"),old,PageEvidence.boundRows(malformed))),q,"").isEmpty(),"malformed hold");
  System.out.println("PASS "+pass+" direct parser cohorts and 3 old/empty/malformed source controls; managed JVM not native.");
 }
}
